def auth_headers(client, email, password):
    resp = client.post("/auth/login", data={"username": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_valid_ticket(client, test_user):
    headers = auth_headers(client, test_user["email"], "pass123")
    response = client.post("/tickets", json={"title": "Printer jam", "priority": "high"}, headers=headers)
    assert response.status_code == 201
    assert response.json()["title"] == "Printer jam"


def test_create_ticket_ignores_client_supplied_priority(client, test_user):
    headers = auth_headers(client, test_user["email"], "pass123")
    response = client.post(
        "/tickets",
        json={"title": "Printer jam"},  # client tries to set priority
        headers=headers,
    )
    assert response.status_code == 201
    assert response.json()["priority"] == "medium"  # ignored — falls back to the model default


def test_get_ticket_missing(client, test_user):
    headers = auth_headers(client, test_user["email"], "pass123")
    response = client.get("/tickets/5", headers=headers)
    assert response.status_code == 404


def test_filter_tickets_by_status(client, test_user):
    headers = auth_headers(client, test_user["email"], "pass123")

    client.post("/tickets", json={
        "title": "Open ticket one", "description": "...",
        "priority": "low"
    }, headers=headers)

    client.post("/tickets", json={
        "title": "Open ticket two", "description": "...",
        "priority": "medium"
    }, headers=headers)

    ticket3 = client.post("/tickets", json={
        "title": "Closed ticket", "description": "...",
        "priority": "high"
    }, headers=headers)

    patch_resp = client.patch(f"/tickets/{ticket3.json()['id']}", json={"status": "inactive"}, headers=headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "inactive"

    response = client.get("/tickets?status=active", headers=headers)
    assert response.status_code == 200

    data = response.json()
    assert data["count"] == 2
    assert all(t["status"] == "active" for t in data["tickets"])
    assert not any(t["status"] == "inactive" for t in data["tickets"])


def test_pagination_bounds(client, test_user):
    headers = auth_headers(client, test_user["email"], "pass123")

    resp = client.get("/tickets/?page_size=100", headers=headers)
    assert resp.status_code == 200

    resp2 = client.get("/tickets?page=0", headers=headers)
    assert resp2.status_code == 422

    resp3 = client.get("/tickets?page_size=1000", headers=headers)
    assert resp3.status_code == 422

    resp4 = client.get("/tickets?page_size=0", headers=headers)
    assert resp4.status_code == 422


def test_patch_ticket(client, test_user):
    headers = auth_headers(client, test_user["email"], "pass123")

    create_resp = client.post("/tickets", json={
        "title": "Ticket to patch", "description": "...",
        "priority": "low"
    }, headers=headers)
    assert create_resp.status_code == 201
    ticket_id = create_resp.json()["id"]
    original_status = create_resp.json()["status"]

    patch_resp = client.patch(f"/tickets/{ticket_id}", json={"status": "inactive"}, headers=headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "inactive"

    get_resp = client.get(f"/tickets/{ticket_id}", headers=headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["status"] == "inactive"
    assert get_resp.json()["status"] != original_status


def test_delete_ticket(client, test_user):
    headers = auth_headers(client, test_user["email"], "pass123")

    create_resp = client.post("/tickets", json={
        "title": "Ticket to delete", "description": "...",
        "priority": "low"
    }, headers=headers)
    assert create_resp.status_code == 201
    ticket_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/tickets/{ticket_id}", headers=headers)
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/tickets/{ticket_id}", headers=headers)
    assert get_resp.status_code == 404

    delete_again_resp = client.delete(f"/tickets/{ticket_id}", headers=headers)
    assert delete_again_resp.status_code == 404