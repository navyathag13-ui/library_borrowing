from datetime import datetime, timedelta, timezone
from app.services.loan_service import _utcnow
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.config import settings
from app.models.book import Book
from app.models.loan import Loan, LoanStatus
from app.models.reservation import Reservation, ReservationStatus
from app.models.user import User


def create_reservation(db: Session, book_id: int, user: User) -> Reservation:
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    if book.available_copies > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Book is currently available — borrow it directly instead of reserving",
        )

    # Prevent duplicate pending reservation
    existing = (
        db.query(Reservation)
        .filter(
            Reservation.book_id == book_id,
            Reservation.user_id == user.id,
            Reservation.status == ReservationStatus.pending,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have a pending reservation for this book",
        )

    # Prevent reserving a book already on active loan by the same user
    active_loan = (
        db.query(Loan)
        .filter(
            Loan.book_id == book_id,
            Loan.user_id == user.id,
            Loan.status.in_([LoanStatus.active, LoanStatus.overdue]),
        )
        .first()
    )
    if active_loan:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have this book checked out",
        )

    now = _utcnow()
    reservation = Reservation(
        book_id=book_id,
        user_id=user.id,
        reserved_at=now,
        expires_at=now + timedelta(days=settings.RESERVATION_EXPIRY_DAYS),
        status=ReservationStatus.pending,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


def cancel_reservation(db: Session, reservation_id: int, user: User) -> Reservation:
    reservation = db.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reservation not found")

    from app.models.user import UserRole
    if user.role != UserRole.librarian and reservation.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your reservation")

    if reservation.status != ReservationStatus.pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot cancel a reservation with status '{reservation.status}'",
        )

    reservation.status = ReservationStatus.cancelled
    db.commit()
    db.refresh(reservation)
    return reservation


def expire_stale_reservations(db: Session) -> int:
    """Expire reservations that have passed their expiry date."""
    now = _utcnow()
    updated = (
        db.query(Reservation)
        .filter(Reservation.status == ReservationStatus.pending, Reservation.expires_at < now)
        .update({"status": ReservationStatus.expired})
    )
    db.commit()
    return updated
