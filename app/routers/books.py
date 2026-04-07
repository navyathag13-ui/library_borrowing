from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.dependencies import get_current_user, require_librarian
from app.models.user import User
from app.schemas.book import BookCreate, BookResponse, BookSearchParams, BookUpdate
from app.services.book_service import (
    create_book,
    delete_book,
    get_book_or_404,
    search_books,
    update_book,
)

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/", response_model=dict)
def list_books(
    query: str | None = Query(None, description="Search by title, author, or ISBN"),
    genre: str | None = Query(None),
    author: str | None = Query(None),
    available_only: bool = Query(False),
    sort_by: str = Query("title", pattern="^(title|author|genre|published_year)$"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Search and filter the book catalog with pagination."""
    params = BookSearchParams(
        query=query,
        genre=genre,
        author=author,
        available_only=available_only,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    books, total = search_books(db, params)
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "results": [BookResponse.model_validate(b) for b in books],
    }


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """Get a single book by ID."""
    return get_book_or_404(db, book_id)


@router.post("/", response_model=BookResponse, status_code=201)
def add_book(
    payload: BookCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian),
):
    """Add a new book to the catalog. Librarian only."""
    return create_book(db, payload)


@router.patch("/{book_id}", response_model=BookResponse)
def edit_book(
    book_id: int,
    payload: BookUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian),
):
    """Update book details. Librarian only."""
    return update_book(db, book_id, payload)


@router.delete("/{book_id}", status_code=204)
def remove_book(
    book_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian),
):
    """Delete a book. Only allowed when no copies are checked out. Librarian only."""
    delete_book(db, book_id)
