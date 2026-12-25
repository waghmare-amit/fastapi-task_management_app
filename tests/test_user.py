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