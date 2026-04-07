from datetime import datetime, timezone
from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
import enum


class LoanStatus(str, enum.Enum):
    active = "active"
    returned = "returned"
    overdue = "overdue"


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    book_id: Mapped[int] = mapped_column(Integer, ForeignKey("books.id"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    borrowed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    due_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    returned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[LoanStatus] = mapped_column(
        Enum(LoanStatus), default=LoanStatus.active, nullable=False, index=True
    )
    fine_amount: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    book: Mapped["Book"] = relationship("Book", back_populates="loans")
    user: Mapped["User"] = relationship("User", back_populates="loans")

    @property
    def is_overdue(self) -> bool:
        if self.status == LoanStatus.returned:
            return False
        # SQLite stores naive datetimes; strip tzinfo for safe comparison
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        due = self.due_date.replace(tzinfo=None) if self.due_date.tzinfo else self.due_date
        return now > due

    def __repr__(self) -> str:
        return f"<Loan id={self.id} book_id={self.book_id} user_id={self.user_id} status={self.status}>"
