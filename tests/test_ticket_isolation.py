import pytest
from app.models import User, Ticket, Roles, Ticket_status, Priorities
from app.security import hash_password  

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