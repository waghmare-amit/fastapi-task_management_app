TASK = {"title": "Study", "description": "FastAPI", "is_completed": False}

def test_create_task(client, make_auth_headers):
    headers = make_auth_headers()
    response = client.post("/tasks/create", json=TASK, headers=headers)
    assert response.status_code == 201
    assert response.json()["title"] == "Study"

def test_tasks_require_token(client):
    assert client.get("/tasks/get_all").status_code == 401

def test_user_cannot_see_other_users_task(client, make_auth_headers):
    headers_a = make_auth_headers("usera", "a@example.com")
    headers_b = make_auth_headers("userb", "b@example.com")

    task_id = client.post("/tasks/create", json=TASK, headers=headers_a).json()["id"]

    response = client.get(f"/tasks/get_one/{task_id}", headers=headers_b)
    assert response.status_code == 404

    assert client.get("/tasks/get_all", headers=headers_b).json() == []