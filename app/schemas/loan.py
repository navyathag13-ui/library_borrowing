from datetime import datetime
from pydantic import BaseModel
from app.models.loan import LoanStatus
from app.schemas.book import BookResponse
from app.schemas.user import UserResponse


class LoanCreate(BaseModel):
    book_id: int


class LoanResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    book_id: int
    user_id: int
    borrowed_at: datetime
    due_date: datetime
    returned_at: datetime | None
    status: LoanStatus
    fine_amount: float
    is_overdue: bool


class LoanDetailResponse(LoanResponse):
    book: BookResponse
    user: UserResponse


class FineResponse(BaseModel):
    loan_id: int
    days_overdue: int
    fine_per_day: float
    total_fine: float
    due_date: datetime
