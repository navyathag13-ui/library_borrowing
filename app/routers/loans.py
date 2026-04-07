from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.dependencies import get_current_user, require_librarian
from app.models.loan import Loan, LoanStatus
from app.models.user import User, UserRole
from app.schemas.loan import FineResponse, LoanCreate, LoanResponse
from app.services.loan_service import borrow_book, get_fine_preview, return_book

router = APIRouter(prefix="/loans", tags=["Loans & Circulation"])


@router.post("/", response_model=LoanResponse, status_code=201)
def checkout(
    payload: LoanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Borrow a book. Creates an active loan with a 14-day due date."""
    return borrow_book(db, payload.book_id, current_user)


@router.post("/{loan_id}/return", response_model=LoanResponse)
def checkin(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return a borrowed book. Calculates overdue fine if applicable."""
    return return_book(db, loan_id, current_user)


@router.get("/{loan_id}/fine", response_model=FineResponse)
def fine_preview(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Preview the current fine for an active or overdue loan."""
    return get_fine_preview(db, loan_id, current_user)


@router.get("/my/history", response_model=list[LoanResponse])
def my_loans(
    status: LoanStatus | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the current user's loan history, optionally filtered by status."""
    query = db.query(Loan).filter(Loan.user_id == current_user.id)
    if status:
        query = query.filter(Loan.status == status)
    return query.order_by(Loan.borrowed_at.desc()).all()


@router.get("/", response_model=list[LoanResponse])
def all_loans(
    user_id: int | None = Query(None),
    status: LoanStatus | None = Query(None),
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian),
):
    """List all loans across all users. Librarian only."""
    query = db.query(Loan)
    if user_id:
        query = query.filter(Loan.user_id == user_id)
    if status:
        query = query.filter(Loan.status == status)
    return query.order_by(Loan.borrowed_at.desc()).all()
