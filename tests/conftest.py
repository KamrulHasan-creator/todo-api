"""
Shared pytest fixtures.

Tests run against their own isolated SQLite file (todo_test.db), NOT
the real todo.db — so running tests never touches your real data.
The `get_db` dependency is swapped out for a session bound to this
test database.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

TEST_DB_PATH = os.path.join(os.path.dirname(__file__), "todo_test.db")
TEST_DATABASE_URL = f"sqlite:///{TEST_DB_PATH}"

# Set env vars BEFORE importing the app, since Settings() reads them at import time.
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from app.main import app  # noqa: E402
from app.core.database import Base, get_db  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from app.core.security import hash_password  # noqa: E402

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function", autouse=True)
def fresh_database():
    """Recreate all tables before every test so tests don't leak state."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def admin_token(client, db_session):
    """Creates an admin user directly in the DB (bypassing the public API) and logs them in."""
    admin = User(
        name="Admin User",
        email="admin@example.com",
        hashed_password=hash_password("adminpass123"),
        role=UserRole.admin,
    )
    db_session.add(admin)
    db_session.commit()

    resp = client.post("/api/auth/login", json={"email": "admin@example.com", "password": "adminpass123"})
    return resp.json()["access_token"]


@pytest.fixture()
def user_token_and_id(client):
    """Registers + logs in a normal user; returns (token, user_id)."""
    client.post(
        "/api/auth/register",
        json={"name": "Kamrul Hasan", "email": "kamrul@example.com", "password": "12345678"},
    )
    resp = client.post("/api/auth/login", json={"email": "kamrul@example.com", "password": "12345678"})
    token = resp.json()["access_token"]

    me_resp = client.get("/api/tasks/summary", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    return token
