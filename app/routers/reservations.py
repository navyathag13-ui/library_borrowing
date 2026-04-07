from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.dependencies import get_current_user, require_librarian
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.reservation import ReservationCreate, ReservationResponse
from app.services.reservation_service import cancel_reservation, create_reservation

router = APIRouter(prefix="/reservations", tags=["Reservations"])


@router.post("/", response_model=ReservationResponse, status_code=201)
def reserve(
    payload: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Reserve a book that is currently unavailable. Joins the waitlist."""
    return create_reservation(db, payload.book_id, current_user)


@router.delete("/{reservation_id}", response_model=ReservationResponse)
def cancel(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Cancel a pending reservation."""
    return cancel_reservation(db, reservation_id, current_user)


@router.get("/my", response_model=list[ReservationResponse])
def my_reservations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the current user's reservations."""
    return (
        db.query(Reservation)
        .filter(Reservation.user_id == current_user.id)
        .order_by(Reservation.reserved_at.desc())
        .all()
    )


@router.get("/", response_model=list[ReservationResponse])
def all_reservations(
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian),
):
    """List all reservations across all users. Librarian only."""
    return db.query(Reservation).order_by(Reservation.reserved_at.desc()).all()
