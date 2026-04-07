from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.config import settings
from app.models.book import Book
from app.models.loan import Loan, LoanStatus
from app.models.reservation import Reservation, ReservationStatus
from app.models.user import User


def _utcnow() -> datetime:
    """Return a naive UTC datetime compatible with SQLite storage."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _naive(dt: datetime) -> datetime:
    """Strip timezone info from a datetime for safe comparison with SQLite values."""
    return dt.replace(tzinfo=None) if dt.tzinfo else dt


def borrow_book(db: Session, book_id: int, user: User) -> Loan:
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    # Enforce per-user loan limit
    active_loans = (
        db.query(Loan)
        .filter(Loan.user_id == user.id, Loan.status.in_([LoanStatus.active, LoanStatus.overdue]))
        .count()
    )
    if active_loans >= settings.MAX_LOANS_PER_USER:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Loan limit reached ({settings.MAX_LOANS_PER_USER} books maximum)",
        )

    # Check if user already has this book
    duplicate = (
        db.query(Loan)
        .filter(
            Loan.user_id == user.id,
            Loan.book_id == book_id,
            Loan.status.in_([LoanStatus.active, LoanStatus.overdue]),
        )
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have this book checked out",
        )

    if book.available_copies < 1:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No copies available. Consider placing a reservation.",
        )

    now = _utcnow()
    loan = Loan(
        book_id=book_id,
        user_id=user.id,
        borrowed_at=now,
        due_date=now + timedelta(days=settings.LOAN_DURATION_DAYS),
        status=LoanStatus.active,
    )
    book.available_copies -= 1

    # Fulfil any reservation this user had for this book
    reservation = (
        db.query(Reservation)
        .filter(
            Reservation.book_id == book_id,
            Reservation.user_id == user.id,
            Reservation.status == ReservationStatus.pending,
        )
        .first()
    )
    if reservation:
        reservation.status = ReservationStatus.fulfilled

    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan


def return_book(db: Session, loan_id: int, user: User) -> Loan:
    loan = db.get(Loan, loan_id)
    if not loan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

    from app.models.user import UserRole
    if user.role != UserRole.librarian and loan.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your loan")

    if loan.status == LoanStatus.returned:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Book already returned"
        )

    now = _utcnow()
    loan.returned_at = now
    loan.status = LoanStatus.returned

    # Calculate fine if overdue
    due = _naive(loan.due_date)
    if now > due:
        days_overdue = (now - due).days
        loan.fine_amount = round(days_overdue * settings.FINE_PER_DAY, 2)

    book = db.get(Book, loan.book_id)
    book.available_copies += 1

    # Notify next reservation when book becomes available
    next_reservation = (
        db.query(Reservation)
        .filter(
            Reservation.book_id == loan.book_id,
            Reservation.status == ReservationStatus.pending,
        )
        .order_by(Reservation.reserved_at)
        .first()
    )
    if next_reservation:
        # In production, send email here. Bump expiry to give them time to claim it.
        next_reservation.expires_at = now + timedelta(days=settings.RESERVATION_EXPIRY_DAYS)

    db.commit()
    db.refresh(loan)
    return loan


def get_fine_preview(db: Session, loan_id: int, user: User) -> dict:
    loan = db.get(Loan, loan_id)
    if not loan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")
    from app.models.user import UserRole
    if user.role != UserRole.librarian and loan.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your loan")

    now = _utcnow()
    due = _naive(loan.due_date)
    if now <= due:
        days_overdue = 0
        fine = 0.0
    else:
        days_overdue = (now - due).days
        fine = round(days_overdue * settings.FINE_PER_DAY, 2)

    return {
        "loan_id": loan_id,
        "days_overdue": days_overdue,
        "fine_per_day": settings.FINE_PER_DAY,
        "total_fine": fine,
        "due_date": loan.due_date,
    }


def sync_overdue_statuses(db: Session) -> int:
    """Mark all past-due active loans as overdue. Called on startup or via cron."""
    now = _utcnow()
    updated = (
        db.query(Loan)
        .filter(Loan.status == LoanStatus.active, Loan.due_date < now)
        .update({"status": LoanStatus.overdue})
    )
    db.commit()
    return updated
