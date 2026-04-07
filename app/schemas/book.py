from datetime import datetime
from pydantic import BaseModel, field_validator


class BookCreate(BaseModel):
    isbn: str
    title: str
    author: str
    genre: str
    description: str | None = None
    published_year: int | None = None
    total_copies: int = 1

    @field_validator("isbn")
    @classmethod
    def isbn_format(cls, v: str) -> str:
        cleaned = v.replace("-", "").replace(" ", "")
        if len(cleaned) not in (10, 13):
            raise ValueError("ISBN must be 10 or 13 digits")
        return cleaned

    @field_validator("total_copies")
    @classmethod
    def copies_positive(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Must have at least 1 copy")
        return v

    @field_validator("published_year")
    @classmethod
    def valid_year(cls, v: int | None) -> int | None:
        if v is not None and (v < 1000 or v > 2100):
            raise ValueError("Published year must be between 1000 and 2100")
        return v


class BookUpdate(BaseModel):
    title: str | None = None
    author: str | None = None
    genre: str | None = None
    description: str | None = None
    published_year: int | None = None
    total_copies: int | None = None


class BookResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    isbn: str
    title: str
    author: str
    genre: str
    description: str | None
    published_year: int | None
    total_copies: int
    available_copies: int
    is_available: bool
    created_at: datetime
    updated_at: datetime


class BookSearchParams(BaseModel):
    query: str | None = None
    genre: str | None = None
    author: str | None = None
    available_only: bool = False
    sort_by: str = "title"
    sort_order: str = "asc"
    page: int = 1
    page_size: int = 20
