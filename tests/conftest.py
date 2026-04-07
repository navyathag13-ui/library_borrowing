"""
Shared pytest fixtures for LibraryHub API tests.
Uses an in-memory SQLite database so tests are fast and isolated.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///:memory:"

# StaticPool ensures all connections share the same in-memory database
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ── Convenience helpers ──────────────────────────────────────────────────────

def register_and_login(client, email, password, full_name="Test User", role="member"):
    client.post("/auth/register", json={
        "email": email, "password": password, "full_name": full_name, "role": role
    })
    resp = client.post("/auth/login", data={"username": email, "password": password})
    return resp.json()["access_token"]


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def librarian_token(client):
    return register_and_login(client, "lib@hub.io", "libpassword1", "Head Librarian", "librarian")


@pytest.fixture()
def member_token(client):
    return register_and_login(client, "alice@hub.io", "alicepass1", "Alice Member", "member")


@pytest.fixture()
def sample_book(client, librarian_token):
    resp = client.post(
        "/books/",
        json={
            "isbn": "9780141439518",
            "title": "Great Expectations",
            "author": "Charles Dickens",
            "genre": "Classic",
            "published_year": 1861,
            "total_copies": 3,
        },
        headers=auth_headers(librarian_token),
    )
    assert resp.status_code == 201
    return resp.json()
