def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_create_task(client, user_token_and_id):
    token = user_token_and_id
    resp = client.post(
        "/api/tasks",
        json={"title": "Complete Python API", "description": "Finish it", "priority": "high", "due_date": "2026-08-20"},
        headers=auth_header(token),
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["status"] == "pending"
    assert data["title"] == "Complete Python API"


def test_get_own_tasks(client, user_token_and_id):
    token = user_token_and_id
    client.post("/api/tasks", json={"title": "Task 1"}, headers=auth_header(token))
    client.post("/api/tasks", json={"title": "Task 2"}, headers=auth_header(token))

    resp = client.get("/api/tasks", headers=auth_header(token))
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert body["total"] == 2
    assert len(body["items"]) == 2


def test_get_task_details(client, user_token_and_id):
    token = user_token_and_id
    create_resp = client.post("/api/tasks", json={"title": "Details Task"}, headers=auth_header(token))
    task_id = create_resp.json()["data"]["id"]

    resp = client.get(f"/api/tasks/{task_id}", headers=auth_header(token))
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "Details Task"


def test_update_task(client, user_token_and_id):
    token = user_token_and_id
    create_resp = client.post("/api/tasks", json={"title": "Old Title"}, headers=auth_header(token))
    task_id = create_resp.json()["data"]["id"]

    resp = client.put(
        f"/api/tasks/{task_id}",
        json={"title": "New Title", "priority": "low"},
        headers=auth_header(token),
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "New Title"


def test_update_task_status_to_in_progress(client, user_token_and_id):
    token = user_token_and_id
    create_resp = client.post("/api/tasks", json={"title": "Status Task"}, headers=auth_header(token))
    task_id = create_resp.json()["data"]["id"]

    resp = client.patch(f"/api/tasks/{task_id}/status", json={"status": "in_progress"}, headers=auth_header(token))
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "in_progress"


def test_complete_task(client, user_token_and_id):
    token = user_token_and_id
    create_resp = client.post("/api/tasks", json={"title": "Finish Me"}, headers=auth_header(token))
    task_id = create_resp.json()["data"]["id"]

    resp = client.patch(f"/api/tasks/{task_id}/status", json={"status": "completed"}, headers=auth_header(token))
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "completed"


def test_invalid_status_rejected(client, user_token_and_id):
    token = user_token_and_id
    create_resp = client.post("/api/tasks", json={"title": "Bad Status Task"}, headers=auth_header(token))
    task_id = create_resp.json()["data"]["id"]

    resp = client.patch(f"/api/tasks/{task_id}/status", json={"status": "not_a_real_status"}, headers=auth_header(token))
    assert resp.status_code == 422


def test_delete_task(client, user_token_and_id):
    token = user_token_and_id
    create_resp = client.post("/api/tasks", json={"title": "Delete Me"}, headers=auth_header(token))
    task_id = create_resp.json()["data"]["id"]

    resp = client.delete(f"/api/tasks/{task_id}", headers=auth_header(token))
    assert resp.status_code == 200

    get_resp = client.get(f"/api/tasks/{task_id}", headers=auth_header(token))
    assert get_resp.status_code == 404


def test_user_cannot_access_another_users_task(client):
    # User A creates a task
    client.post("/api/auth/register", json={"name": "User A", "email": "a@example.com", "password": "12345678"})
    login_a = client.post("/api/auth/login", json={"email": "a@example.com", "password": "12345678"})
    token_a = login_a.json()["access_token"]
    create_resp = client.post("/api/tasks", json={"title": "A's Task"}, headers=auth_header(token_a))
    task_id = create_resp.json()["data"]["id"]

    # User B tries to access it
    client.post("/api/auth/register", json={"name": "User B", "email": "b@example.com", "password": "12345678"})
    login_b = client.post("/api/auth/login", json={"email": "b@example.com", "password": "12345678"})
    token_b = login_b.json()["access_token"]

    resp = client.get(f"/api/tasks/{task_id}", headers=auth_header(token_b))
    # 404, not 403 — prevents confirming the task's existence to a non-owner
    assert resp.status_code == 404


def test_task_summary(client, user_token_and_id):
    token = user_token_and_id
    client.post("/api/tasks", json={"title": "T1"}, headers=auth_header(token))
    t2 = client.post("/api/tasks", json={"title": "T2"}, headers=auth_header(token)).json()["data"]["id"]
    client.patch(f"/api/tasks/{t2}/status", json={"status": "completed"}, headers=auth_header(token))

    resp = client.get("/api/tasks/summary", headers=auth_header(token))
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] == 2
    assert data["completed"] == 1
    assert data["pending"] == 1


def test_empty_title_rejected(client, user_token_and_id):
    token = user_token_and_id
    resp = client.post("/api/tasks", json={"title": ""}, headers=auth_header(token))
    assert resp.status_code == 422
