import pytest
from tests.conftest import auth_headers


def test_add_book_as_librarian(client, librarian_token):
    resp = client.post(
        "/books/",
        json={
            "isbn": "9780743273565",
            "title": "The Great Gatsby",
            "author": "F. Scott Fitzgerald",
            "genre": "Classic",
            "published_year": 1925,
            "total_copies": 2,
        },
        headers=auth_headers(librarian_token),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "The Great Gatsby"
    assert data["available_copies"] == 2
    assert data["is_available"] is True


def test_add_book_as_member_forbidden(client, member_token):
    resp = client.post(
        "/books/",
        json={"isbn": "9780000000001", "title": "Test", "author": "A", "genre": "G"},
        headers=auth_headers(member_token),
    )
    assert resp.status_code == 403


def test_duplicate_isbn_rejected(client, librarian_token, sample_book):
    resp = client.post(
        "/books/",
        json={
            "isbn": sample_book["isbn"],
            "title": "Duplicate",
            "author": "B",
            "genre": "G",
        },
        headers=auth_headers(librarian_token),
    )
    assert resp.status_code == 409


def test_get_book_by_id(client, member_token, sample_book):
    resp = client.get(f"/books/{sample_book['id']}", headers=auth_headers(member_token))
    assert resp.status_code == 200
    assert resp.json()["isbn"] == sample_book["isbn"]


def test_search_books_by_title(client, member_token, sample_book):
    resp = client.get("/books/?query=Great", headers=auth_headers(member_token))
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    assert any("Great" in b["title"] for b in data["results"])


def test_filter_available_only(client, member_token, sample_book):
    resp = client.get("/books/?available_only=true", headers=auth_headers(member_token))
    assert resp.status_code == 200
    for book in resp.json()["results"]:
        assert book["available_copies"] > 0


def test_update_book(client, librarian_token, sample_book):
    resp = client.patch(
        f"/books/{sample_book['id']}",
        json={"total_copies": 5},
        headers=auth_headers(librarian_token),
    )
    assert resp.status_code == 200
    assert resp.json()["total_copies"] == 5


def test_invalid_isbn_rejected(client, librarian_token):
    resp = client.post(
        "/books/",
        json={"isbn": "123", "title": "Bad ISBN", "author": "A", "genre": "G"},
        headers=auth_headers(librarian_token),
    )
    assert resp.status_code == 422
