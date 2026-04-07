import pytest
from tests.conftest import auth_headers, register_and_login


def test_borrow_and_return(client, member_token, sample_book):
    # Borrow
    resp = client.post(
        "/loans/",
        json={"book_id": sample_book["id"]},
        headers=auth_headers(member_token),
    )
    assert resp.status_code == 201
    loan = resp.json()
    assert loan["status"] == "active"
    assert loan["book_id"] == sample_book["id"]
    assert loan["fine_amount"] == 0.0

    # Available copies decremented
    book = client.get(f"/books/{sample_book['id']}", headers=auth_headers(member_token)).json()
    assert book["available_copies"] == sample_book["available_copies"] - 1

    # Return
    resp = client.post(f"/loans/{loan['id']}/return", headers=auth_headers(member_token))
    assert resp.status_code == 200
    returned = resp.json()
    assert returned["status"] == "returned"
    assert returned["returned_at"] is not None


def test_borrow_unavailable_book(client, librarian_token, member_token):
    # Add a book with 1 copy
    book = client.post(
        "/books/",
        json={"isbn": "9780000000002", "title": "Scarce", "author": "A", "genre": "G", "total_copies": 1},
        headers=auth_headers(librarian_token),
    ).json()

    # First member borrows it
    client.post("/loans/", json={"book_id": book["id"]}, headers=auth_headers(member_token))

    # Second member tries to borrow — should fail
    token2 = register_and_login(client, "bob@hub.io", "bobpassword", role="member")
    resp = client.post("/loans/", json={"book_id": book["id"]}, headers=auth_headers(token2))
    assert resp.status_code == 409
    assert "No copies available" in resp.json()["detail"]


def test_cannot_borrow_same_book_twice(client, member_token, sample_book):
    client.post("/loans/", json={"book_id": sample_book["id"]}, headers=auth_headers(member_token))
    resp = client.post("/loans/", json={"book_id": sample_book["id"]}, headers=auth_headers(member_token))
    assert resp.status_code == 409
    assert "already have" in resp.json()["detail"]


def test_double_return_rejected(client, member_token, sample_book):
    loan = client.post(
        "/loans/", json={"book_id": sample_book["id"]}, headers=auth_headers(member_token)
    ).json()
    client.post(f"/loans/{loan['id']}/return", headers=auth_headers(member_token))
    resp = client.post(f"/loans/{loan['id']}/return", headers=auth_headers(member_token))
    assert resp.status_code == 409


def test_fine_preview_no_overdue(client, member_token, sample_book):
    loan = client.post(
        "/loans/", json={"book_id": sample_book["id"]}, headers=auth_headers(member_token)
    ).json()
    resp = client.get(f"/loans/{loan['id']}/fine", headers=auth_headers(member_token))
    assert resp.status_code == 200
    data = resp.json()
    assert data["days_overdue"] == 0
    assert data["total_fine"] == 0.0


def test_my_loan_history(client, member_token, sample_book):
    client.post("/loans/", json={"book_id": sample_book["id"]}, headers=auth_headers(member_token))
    resp = client.get("/loans/my/history", headers=auth_headers(member_token))
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_librarian_can_view_all_loans(client, librarian_token, member_token, sample_book):
    client.post("/loans/", json={"book_id": sample_book["id"]}, headers=auth_headers(member_token))
    resp = client.get("/loans/", headers=auth_headers(librarian_token))
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_member_cannot_view_all_loans(client, member_token):
    resp = client.get("/loans/", headers=auth_headers(member_token))
    assert resp.status_code == 403
