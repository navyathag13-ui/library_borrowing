import pytest
from tests.conftest import auth_headers, register_and_login


def test_register_new_user(client):
    resp = client.post("/auth/register", json={
        "email": "new@hub.io",
        "password": "securepass1",
        "full_name": "New User",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@hub.io"
    assert data["role"] == "member"
    assert "hashed_password" not in data


def test_register_duplicate_email(client):
    payload = {"email": "dup@hub.io", "password": "pass1234", "full_name": "Dup"}
    client.post("/auth/register", json=payload)
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 409
    assert "already registered" in resp.json()["detail"]


def test_register_password_too_short(client):
    resp = client.post("/auth/register", json={
        "email": "x@hub.io", "password": "short", "full_name": "X"
    })
    assert resp.status_code == 422


def test_login_success(client):
    register_and_login(client, "login@hub.io", "testpass1")
    resp = client.post("/auth/login", data={"username": "login@hub.io", "password": "testpass1"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password(client):
    register_and_login(client, "wrong@hub.io", "correctpass")
    resp = client.post("/auth/login", data={"username": "wrong@hub.io", "password": "wrongpass"})
    assert resp.status_code == 401


def test_protected_route_without_token(client):
    resp = client.get("/books/")
    assert resp.status_code == 401


def test_get_me(client, member_token):
    resp = client.get("/users/me", headers=auth_headers(member_token))
    assert resp.status_code == 200
    assert resp.json()["email"] == "alice@hub.io"
