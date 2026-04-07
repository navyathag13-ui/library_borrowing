import pytest
from tests.conftest import auth_headers, register_and_login


def test_reserve_unavailable_book(client, librarian_token, member_token):
    # Add book with 1 copy
    book = client.post(
        "/books/",
        json={"isbn": "9780000000003", "title": "Popular", "author": "A", "genre": "G", "total_copies": 1},
        headers=auth_headers(librarian_token),
    ).json()

    # Member 1 borrows it
    client.post("/loans/", json={"book_id": book["id"]}, headers=auth_headers(member_token))

    # Member 2 reserves it
    token2 = register_and_login(client, "carol@hub.io", "carolpass1", role="member")
    resp = client.post("/reservations/", json={"book_id": book["id"]}, headers=auth_headers(token2))
    assert resp.status_code == 201
    assert resp.json()["status"] == "pending"


def test_cannot_reserve_available_book(client, member_token, sample_book):
    resp = client.post(
        "/reservations/", json={"book_id": sample_book["id"]}, headers=auth_headers(member_token)
    )
    assert resp.status_code == 409
    assert "available" in resp.json()["detail"]


def test_cancel_reservation(client, librarian_token, member_token):
    book = client.post(
        "/books/",
        json={"isbn": "9780000000004", "title": "Rare", "author": "B", "genre": "G", "total_copies": 1},
        headers=auth_headers(librarian_token),
    ).json()
    client.post("/loans/", json={"book_id": book["id"]}, headers=auth_headers(member_token))

    token2 = register_and_login(client, "dave@hub.io", "davepass12", role="member")
    res = client.post(
        "/reservations/", json={"book_id": book["id"]}, headers=auth_headers(token2)
    ).json()

    cancel_resp = client.delete(f"/reservations/{res['id']}", headers=auth_headers(token2))
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "cancelled"


def test_duplicate_reservation_rejected(client, librarian_token, member_token):
    book = client.post(
        "/books/",
        json={"isbn": "9780000000005", "title": "Busy", "author": "C", "genre": "G", "total_copies": 1},
        headers=auth_headers(librarian_token),
    ).json()
    client.post("/loans/", json={"book_id": book["id"]}, headers=auth_headers(member_token))

    token2 = register_and_login(client, "eve@hub.io", "evepassword", role="member")
    client.post("/reservations/", json={"book_id": book["id"]}, headers=auth_headers(token2))
    resp = client.post("/reservations/", json={"book_id": book["id"]}, headers=auth_headers(token2))
    assert resp.status_code == 409
