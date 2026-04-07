from datetime import datetime
from pydantic import BaseModel
from app.models.reservation import ReservationStatus


class ReservationCreate(BaseModel):
    book_id: int


class ReservationResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    book_id: int
    user_id: int
    reserved_at: datetime
    expires_at: datetime
    status: ReservationStatus
