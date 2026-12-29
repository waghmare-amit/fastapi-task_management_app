def test_register_user(client):
    response = client.post("/user/register", json={
        "username": "user1",
        "password": "password123",
        "name": "User one",
        "age": 20,
        "email": "user1@example.com",
    })
    assert response.status_code == 201
    assert "hashed_password" not in response.json()
    assert "password" not in response.json()

def test_register_duplicate_username(client):
    body = {"username": "user1", "password": "password123", "name": "A", "age": 20, "email": "a@example.com"}
    client.post("/user/register", json=body)
    body["email"] = "b@example.com"
    response = client.post("/user/register", json=body)
    assert response.status_code == 409

def test_login_wrong_password(client, make_auth_headers):
    make_auth_headers()
    response = client.post("/user/login", json={"username": "user1", "password": "wrong"})
    assert response.status_code == 401

def login_tokens(client, username="user1", email="user1@example.com", password="password123"):
    client.post("/user/register", json={
        "username": username, "password": password,
        "name": "Test User", "age": 20, "email": email,
    })
    return client.post("/user/login", json={"username": username, "password": password}).json()


def test_login_returns_both_tokens(client):
    tokens = login_tokens(client)
    assert "access_token" in tokens
    assert "refresh_token" in tokens


def test_refresh_returns_working_access_token(client):
    tokens = login_tokens(client)
    res = client.post("/user/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert res.status_code == 200

    headers = {"Authorization": f"Bearer {res.json()['access_token']}"}
    assert client.get("/user/is_auth", headers=headers).status_code == 200


def test_access_token_rejected_by_refresh(client):
    tokens = login_tokens(client)
    res = client.post("/user/refresh", json={"refresh_token": tokens["access_token"]})
    assert res.status_code == 401


def test_refresh_token_rejected_on_protected_route(client):
    tokens = login_tokens(client)
    headers = {"Authorization": f"Bearer {tokens['refresh_token']}"}
    assert client.get("/user/is_auth", headers=headers).status_code == 401


def test_garbage_refresh_token_returns_401(client):
    res = client.post("/user/refresh", json={"refresh_token": "not-a-token"})
    assert res.status_code == 401