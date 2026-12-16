import pytest
from app.models import User, Ticket, Roles, Ticket_status, Priorities
from app.security import hash_password
from jose import jwt
from datetime import datetime, timezone, timedelta
from app.config import settings


# ---------- FIXTURES ----------

@pytest.fixture
def customer_a(db_session):
    user = User(
        name="Customer A",
        email="a@example.com",
        hashed_password=hash_password("pass123"),
        role=Roles.customer,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def customer_b(db_session):
    user = User(
        name="Customer B",
        email="b@example.com",
        hashed_password=hash_password("pass123"),
        role=Roles.customer,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def agent_user(db_session):
    user = User(
        name="Agent",
        email="agent@example.com",
        hashed_password=hash_password("pass123"),
        role=Roles.agent,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def ticket_owned_by_b(db_session, customer_b):
    ticket = Ticket(
        title="B's private ticket",
        description="Should not be visible to A",
        priority=Priorities.medium,
        status=Ticket_status.active,
        owner_id=customer_b.id,
    )
    db_session.add(ticket)
    db_session.commit()
    db_session.refresh(ticket)
    return ticket


def auth_headers(client, email, password):
    resp = client.post("/auth/login", data={"username": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ---------- EXISTING ISOLATION TESTS (unchanged) ----------

# 1. LIST
def test_customer_a_cannot_list_customer_b_ticket(client, customer_a, ticket_owned_by_b):
    headers = auth_headers(client, "a@example.com", "pass123")
    resp = client.get("/tickets/", headers=headers)
    assert resp.status_code == 200
    ticket_ids = [t["id"] for t in resp.json()["tickets"]]
    assert ticket_owned_by_b.id not in ticket_ids


# 2. READ
def test_customer_a_cannot_read_customer_b_ticket(client, customer_a, ticket_owned_by_b):
    headers = auth_headers(client, "a@example.com", "pass123")
    resp = client.get(f"/tickets/{ticket_owned_by_b.id}", headers=headers)
    assert resp.status_code == 404


# 3. UPDATE
def test_customer_a_cannot_update_customer_b_ticket(client, db_session, customer_a, ticket_owned_by_b):
    headers = auth_headers(client, "a@example.com", "pass123")
    resp = client.patch(
        f"/tickets/{ticket_owned_by_b.id}",
        json={"status": "inactive"},
        headers=headers,
    )
    assert resp.status_code == 404

    db_session.refresh(ticket_owned_by_b)
    assert ticket_owned_by_b.status == Ticket_status.active  # untouched


# 4. DELETE
def test_customer_a_cannot_delete_customer_b_ticket(client, db_session, customer_a, ticket_owned_by_b):
    headers = auth_headers(client, "a@example.com", "pass123")
    resp = client.delete(f"/tickets/{ticket_owned_by_b.id}", headers=headers)
    assert resp.status_code == 404

    still_there = db_session.get(Ticket, ticket_owned_by_b.id)
    assert still_there is not None


# 5. Positive control: agent CAN read B's ticket
def test_agent_can_read_customer_b_ticket(client, agent_user, ticket_owned_by_b):
    headers = auth_headers(client, "agent@example.com", "pass123")
    resp = client.get(f"/tickets/{ticket_owned_by_b.id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == ticket_owned_by_b.id


# 6. Positive control: B can read their OWN ticket
def test_customer_b_can_read_own_ticket(client, customer_b, ticket_owned_by_b):
    headers = auth_headers(client, "b@example.com", "pass123")
    resp = client.get(f"/tickets/{ticket_owned_by_b.id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == ticket_owned_by_b.id


# ---------- NEW: AUTH EDGE CASES ----------

def test_login_wrong_password_returns_401(client, customer_a):
    resp = client.post("/auth/login", data={"username": "a@example.com", "password": "wrongpass"})
    assert resp.status_code == 401


@pytest.mark.parametrize("corrupt", ["missing", "malformed", "tampered"])
def test_protected_route_rejects_bad_tokens(client, customer_a, corrupt):
    good_headers = auth_headers(client, "a@example.com", "pass123")
    token = good_headers["Authorization"].split(" ")[1]

    if corrupt == "missing":
        headers = {}
    elif corrupt == "malformed":
        headers = {"Authorization": "Bearer not-a-real-jwt"}
    else:  # tampered
        header, payload, signature = token.split(".")
        mid = len(signature) // 2
        chars = list(signature)
        chars[mid] = "a" if chars[mid] != "a" else "b"
        tampered_signature = "".join(chars)
        tampered_token = f"{header}.{payload}.{tampered_signature}"
        headers = {"Authorization": f"Bearer {tampered_token}"}

    resp = client.get("/tickets/", headers=headers)
    assert resp.status_code == 401


# ---------- NEW: OWNERSHIP TAMPERING ----------

def test_patch_cannot_change_owner_id(client, customer_a, customer_b, db_session):
    ticket = Ticket(
        title="A's ticket",
        description="desc",
        priority=Priorities.medium,
        status=Ticket_status.active,
        owner_id=customer_a.id,
    )
    db_session.add(ticket)
    db_session.commit()
    db_session.refresh(ticket)

    headers = auth_headers(client, "a@example.com", "pass123")
    resp = client.patch(
        f"/tickets/{ticket.id}",
        json={"status": "inactive", "owner_id": customer_b.id},
        headers=headers,
    )
    assert resp.status_code in (200, 422)
    if resp.status_code == 200:
        assert resp.json()["owner_id"] == customer_a.id





# ---------- REGISTER ----------

def test_register_duplicate_email_returns_409(client):
    payload = {
        "name": "Dup User",
        "email": "dup@example.com",
        "password": "password123",
        "role": "customer",
    }
    r1 = client.post("/auth/register", json=payload)
    assert r1.status_code == 201

    r2 = client.post("/auth/register", json=payload)
    assert r2.status_code == 409


# ---------- EXPIRED TOKEN ----------

def test_protected_route_rejects_expired_token(client, customer_a):
    expired_payload = {
        "sub": customer_a.email,
        "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
    }
    expired_token = jwt.encode(expired_payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    resp = client.get("/tickets/", headers={"Authorization": f"Bearer {expired_token}"})
    assert resp.status_code == 401