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

def create(client, headers, title="Study", **extra):
    body = {"title": title, "description": "FastAPI", "is_completed": False, **extra}
    return client.post("/tasks/create", json=body, headers=headers).json()


# ---------- update ----------

def test_partial_update_changes_only_sent_field(client, make_auth_headers):
    headers = make_auth_headers()
    task = create(client, headers)

    response = client.patch(
        f"/tasks/update/{task['id']}", json={"is_completed": True}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["is_completed"] is True
    assert response.json()["title"] == "Study"
    assert response.json()["description"] == "FastAPI"


def test_update_foreign_task_returns_404(client, make_auth_headers):
    headers_a = make_auth_headers("usera", "a@example.com")
    headers_b = make_auth_headers("userb", "b@example.com")
    task = create(client, headers_a)

    response = client.patch(
        f"/tasks/update/{task['id']}", json={"title": "Hacked"}, headers=headers_b
    )
    assert response.status_code == 404

    original = client.get(f"/tasks/get_one/{task['id']}", headers=headers_a).json()
    assert original["title"] == "Study"


# ---------- delete ----------

def test_delete_own_task_then_second_delete_returns_404(client, make_auth_headers):
    headers = make_auth_headers()
    task = create(client, headers)

    assert client.delete(f"/tasks/delete/{task['id']}", headers=headers).status_code == 200
    assert client.delete(f"/tasks/delete/{task['id']}", headers=headers).status_code == 404


def test_delete_foreign_task_returns_404(client, make_auth_headers):
    headers_a = make_auth_headers("usera", "a@example.com")
    headers_b = make_auth_headers("userb", "b@example.com")
    task = create(client, headers_a)

    assert client.delete(f"/tasks/delete/{task['id']}", headers=headers_b).status_code == 404
    assert client.get(f"/tasks/get_one/{task['id']}", headers=headers_a).status_code == 200


# ---------- pagination ----------

def test_pagination_limit_and_skip(client, make_auth_headers):
    headers = make_auth_headers()
    for i in range(7):
        create(client, headers, title=f"Task {i}")

    first = client.get("/tasks/get_all?limit=5", headers=headers).json()
    assert len(first) == 5

    second = client.get("/tasks/get_all?skip=5&limit=5", headers=headers).json()
    assert len(second) == 2


def test_limit_above_cap_returns_422(client, make_auth_headers):
    headers = make_auth_headers()
    assert client.get("/tasks/get_all?limit=1000", headers=headers).status_code == 422


# ---------- filter ----------

def test_is_completed_filter(client, make_auth_headers):
    headers = make_auth_headers()
    done = create(client, headers, title="Done task")
    create(client, headers, title="Open task")
    client.patch(f"/tasks/update/{done['id']}", json={"is_completed": True}, headers=headers)

    completed = client.get("/tasks/get_all?is_completed=true", headers=headers).json()
    assert [t["title"] for t in completed] == ["Done task"]

    not_completed = client.get("/tasks/get_all?is_completed=false", headers=headers).json()
    assert [t["title"] for t in not_completed] == ["Open task"]

    assert len(client.get("/tasks/get_all", headers=headers).json()) == 2