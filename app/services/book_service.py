from sqlalchemy.orm import Session
from sqlalchemy import or_, asc, desc
from fastapi import HTTPException, status
from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate, BookSearchParams


def create_book(db: Session, payload: BookCreate) -> Book:
    existing = db.query(Book).filter(Book.isbn == payload.isbn).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Book with ISBN '{payload.isbn}' already exists",
        )
    book = Book(
        isbn=payload.isbn,
        title=payload.title,
        author=payload.author,
        genre=payload.genre,
        description=payload.description,
        published_year=payload.published_year,
        total_copies=payload.total_copies,
        available_copies=payload.total_copies,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


def get_book_or_404(db: Session, book_id: int) -> Book:
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


def update_book(db: Session, book_id: int, payload: BookUpdate) -> Book:
    book = get_book_or_404(db, book_id)
    updates = payload.model_dump(exclude_none=True)
    if "total_copies" in updates:
        delta = updates["total_copies"] - book.total_copies
        book.available_copies = max(0, book.available_copies + delta)
    for field, value in updates.items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book_id: int) -> None:
    book = get_book_or_404(db, book_id)
    if book.available_copies < book.total_copies:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete book while copies are checked out",
        )
    db.delete(book)
    db.commit()


def search_books(db: Session, params: BookSearchParams) -> tuple[list[Book], int]:
    query = db.query(Book)

    if params.query:
        term = f"%{params.query}%"
        query = query.filter(
            or_(Book.title.ilike(term), Book.author.ilike(term), Book.isbn.ilike(term))
        )
    if params.genre:
        query = query.filter(Book.genre.ilike(f"%{params.genre}%"))
    if params.author:
        query = query.filter(Book.author.ilike(f"%{params.author}%"))
    if params.available_only:
        query = query.filter(Book.available_copies > 0)

    total = query.count()

    sort_col = getattr(Book, params.sort_by, Book.title)
    order_fn = asc if params.sort_order == "asc" else desc
    query = query.order_by(order_fn(sort_col))

    offset = (params.page - 1) * params.page_size
    books = query.offset(offset).limit(params.page_size).all()

    return books, total
