import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from src.utils.db import Base, get_db
from src.utils.settings import settings

test_engine = create_engine(url=settings.TEST_DB_CONNECTION)
TestSession = sessionmaker(bind=test_engine)

@pytest.fixture
def setup_tables():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)

def get_test_db():
    session = TestSession()

    try:
        yield session
    finally:
        session.close()

@pytest.fixture
def client(setup_tables):
    app.dependency_overrides[get_db] = get_test_db
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.fixture
def make_auth_headers(client):
    def _make(username="user1", email="user1@example.com", password="password123"):
        client.post("/user/register", json={
            "username": username,
            "password": password,
            "name": "Test User",
            "age": 20,
            "email": email,
        })
        res = client.post("/user/login", json={"username": username, "password": password})
        access_token = res.json()["access_token"]
        return {"Authorization": f"Bearer {access_token}"}
    return _make