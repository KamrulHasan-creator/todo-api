def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def _create_user_and_task(client, name="Kamrul", email="kamrul@example.com"):
    client.post("/api/auth/register", json={"name": name, "email": email, "password": "12345678"})
    login = client.post("/api/auth/login", json={"email": email, "password": "12345678"})
    token = login.json()["access_token"]
    task = client.post("/api/tasks", json={"title": "Sample Task"}, headers=auth_header(token)).json()["data"]
    return token, task


def test_normal_user_cannot_access_admin_endpoint(client, user_token_and_id):
    token = user_token_and_id
    resp = client.get("/api/admin/tasks", headers=auth_header(token))
    assert resp.status_code == 403


def test_admin_login(client, admin_token):
    assert admin_token is not None


def test_admin_can_see_all_tasks(client, admin_token):
    _create_user_and_task(client, "User One", "u1@example.com")
    _create_user_and_task(client, "User Two", "u2@example.com")

    resp = client.get("/api/admin/tasks", headers=auth_header(admin_token))
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] == 2


def test_admin_can_filter_tasks_by_user(client, admin_token):
    _, task1 = _create_user_and_task(client, "User One", "u1@example.com")
    _create_user_and_task(client, "User Two", "u2@example.com")

    resp = client.get(f"/api/admin/tasks?user_id={task1['user_id']}", headers=auth_header(admin_token))
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] == 1


def test_admin_get_task_details_includes_owner(client, admin_token):
    _, task = _create_user_and_task(client)
    resp = client.get(f"/api/admin/tasks/{task['id']}", headers=auth_header(admin_token))
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert body["user"]["email"] == "kamrul@example.com"
    # Sensitive info like password hash must never appear
    assert "hashed_password" not in body["user"]


def test_admin_can_create_comment(client, admin_token):
    _, task = _create_user_and_task(client)
    resp = client.post(
        f"/api/admin/tasks/{task['id']}/comments",
        json={"comment": "Please complete this task before the deadline."},
        headers=auth_header(admin_token),
    )
    assert resp.status_code == 201
    assert resp.json()["data"]["comment"] == "Please complete this task before the deadline."


def test_admin_can_view_comments(client, admin_token):
    _, task = _create_user_and_task(client)
    client.post(
        f"/api/admin/tasks/{task['id']}/comments",
        json={"comment": "First comment"},
        headers=auth_header(admin_token),
    )
    resp = client.get(f"/api/admin/tasks/{task['id']}/comments", headers=auth_header(admin_token))
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


def test_normal_user_cannot_comment(client, user_token_and_id):
    token = user_token_and_id
    task = client.post("/api/tasks", json={"title": "My Task"}, headers=auth_header(token)).json()["data"]
    resp = client.post(
        f"/api/admin/tasks/{task['id']}/comments",
        json={"comment": "Trying to comment"},
        headers=auth_header(token),
    )
    assert resp.status_code == 403


def test_admin_task_summary(client, admin_token):
    _create_user_and_task(client, "User One", "u1@example.com")
    _create_user_and_task(client, "User Two", "u2@example.com")

    resp = client.get("/api/admin/tasks/summary", headers=auth_header(admin_token))
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] == 2
    assert data["pending"] == 2
