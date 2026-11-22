def test_create_valid_ticket(client,test_user):
    response = client.post("/tickets",json={"title":"Printer jam","priority":"high","owner_id":test_user["id"]})
    assert response.status_code==201
    assert response.json()["title"]=="Printer jam"

def test_create_invalid_ticket(client,test_user):
    response = client.post("/tickets",json={"title":"Printer jam","priority":"Low","owner_id":test_user["id"]})
    assert response.status_code==422

def test_get_ticket_missing(client):
    response = client.get("/tickets/5")
    assert response.status_code == 404

def test_filter_tickets_by_status(client,test_user):
    client.post("/tickets", json={
        "title": "Open ticket one", "description": "...", 
        "priority": "low", "owner_id": test_user['id']
    })  # defaults to status "open" presumably
    
    client.post("/tickets", json={
        "title": "Open ticket two", "description": "...",
        "priority": "medium", "owner_id": test_user['id']
    })
    
    ticket3 = client.post("/tickets", json={
        "title": "Closed ticket", "description": "...",
        "priority": "high", "owner_id": test_user['id']
    })

    client.patch(f"/tickets/{ticket3.json()['id']}",json={'status':'inactive'})
    patch_resp = client.patch(f"/tickets/{ticket3.json()['id']}", json={'status': 'inactive'})
    assert patch_resp.status_code == 200
    assert patch_resp.json()['status'] == 'inactive'

    response = client.get("/tickets?status=active")

    assert response.status_code==200

    data = response.json()

    assert data['count']==2
    assert all(t["status"]=="active" for t in data["tickets"])
    assert not any(t["status"]=="inactive" for t in data["tickets"])

def test_pagination_bounds(client):
    resp=client.get("/tickets/?page_size=100")
    assert resp.status_code==200

    resp2=client.get("/tickets?page=0")
    assert resp2.status_code==422

    resp3=client.get("/tickets?page_size=1000")
    assert resp3.status_code==422

    resp4=client.get("/tickets?page_size=0")
    assert resp4.status_code==422

def test_patch_ticket(client, test_user):
    create_resp = client.post("/tickets", json={
        "title": "Ticket to patch", "description": "...",
        "priority": "low", "owner_id": test_user['id']
    })
    assert create_resp.status_code == 201
    ticket_id = create_resp.json()["id"]
    original_status = create_resp.json()["status"]

    patch_resp = client.patch(f"/tickets/{ticket_id}", json={"status": "inactive"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "inactive"

    # Confirm it actually persisted, not just reflected in the PATCH response
    get_resp = client.get(f"/tickets/{ticket_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["status"] == "inactive"
    assert get_resp.json()["status"] != original_status

def test_delete_ticket(client, test_user):
    create_resp = client.post("/tickets", json={
        "title": "Ticket to delete", "description": "...",
        "priority": "low", "owner_id": test_user['id']
    })
    assert create_resp.status_code == 201
    ticket_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/tickets/{ticket_id}")
    assert delete_resp.status_code == 204

    # Confirm it's actually gone, not just a 204 with the row still there
    get_resp = client.get(f"/tickets/{ticket_id}")
    assert get_resp.status_code == 404

    # Deleting again should 404, not crash or falsely succeed
    delete_again_resp = client.delete(f"/tickets/{ticket_id}")
    assert delete_again_resp.status_code == 404