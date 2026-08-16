def test_register_user_success(client):
    resp = client.post(
        "/api/auth/register",
        json={"name": "Kamrul Hasan", "email": "kamrul@example.com", "password": "12345678"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["role"] == "user"


def test_register_duplicate_email_fails(client):
    payload = {"name": "Kamrul Hasan", "email": "dup@example.com", "password": "12345678"}
    client.post("/api/auth/register", json=payload)
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 400
    assert resp.json()["success"] is False


def test_cannot_self_assign_admin_role(client):
    """Even if role is passed in the request body, it must be ignored."""
    resp = client.post(
        "/api/auth/register",
        json={
            "name": "Hacker",
            "email": "hacker@example.com",
            "password": "12345678",
            "role": "super_admin",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["data"]["role"] == "user"


def test_login_success(client):
    client.post(
        "/api/auth/register",
        json={"name": "Kamrul Hasan", "email": "kamrul@example.com", "password": "12345678"},
    )
    resp = client.post("/api/auth/login", json={"email": "kamrul@example.com", "password": "12345678"})
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password_fails(client):
    client.post(
        "/api/auth/register",
        json={"name": "Kamrul Hasan", "email": "kamrul@example.com", "password": "12345678"},
    )
    resp = client.post("/api/auth/login", json={"email": "kamrul@example.com", "password": "wrongpass"})
    assert resp.status_code == 401


def test_unauthorized_request_without_token(client):
    resp = client.get("/api/tasks")
    assert resp.status_code == 401


def test_validation_error_on_short_password(client):
    resp = client.post(
        "/api/auth/register",
        json={"name": "X", "email": "shortpass@example.com", "password": "123"},
    )
    assert resp.status_code == 422
    assert resp.json()["success"] is False
