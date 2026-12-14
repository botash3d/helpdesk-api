def test_replay_used_refresh_token_is_rejected(client, db_session, test_user):
    login_resp = client.post(
        "/auth/login",
        data={"username": test_user["email"], "password": "pass123"},
    )
    assert login_resp.status_code == 200
    login_body = login_resp.json()
    assert "refresh_token" in login_body
    first_refresh_token = login_body["refresh_token"]

    refresh_resp_1 = client.post(
        "/auth/refresh",
        json={"refresh_token": first_refresh_token},
    )
    assert refresh_resp_1.status_code == 200
    second_refresh_token = refresh_resp_1.json()["refresh_token"]
    assert second_refresh_token != first_refresh_token

    replay_resp = client.post(
        "/auth/refresh",
        json={"refresh_token": first_refresh_token},
    )
    assert replay_resp.status_code == 401
    assert "reuse detected" in replay_resp.json()["error"]["message"].lower()
    second_use_resp = client.post(
        "/auth/refresh",
        json={"refresh_token": second_refresh_token},
    )
    assert second_use_resp.status_code == 401


def test_logout_revokes_token_and_it_cannot_be_reused(client, db_session, test_user):
    login_resp = client.post(
        "/auth/login",
        data={"username": test_user["email"], "password": "pass123"},
    )
    refresh_token = login_resp.json()["refresh_token"]

    logout_resp = client.post(
        "/auth/logout",
        json={"refresh_token": refresh_token},
    )
    assert logout_resp.status_code == 204

    reuse_resp = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert reuse_resp.status_code == 401


def test_logout_is_idempotent_on_already_revoked_token(client, db_session, test_user):
    login_resp = client.post(
        "/auth/login",
        data={"username": test_user["email"], "password": "pass123"},
    )
    refresh_token = login_resp.json()["refresh_token"]

    first_logout = client.post("/auth/logout", json={"refresh_token": refresh_token})
    assert first_logout.status_code == 204

    second_logout = client.post("/auth/logout", json={"refresh_token": refresh_token})
    assert second_logout.status_code == 204