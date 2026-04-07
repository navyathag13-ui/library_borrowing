from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth, books, loans, reservations, users
from app.services.loan_service import sync_overdue_statuses
from app.services.reservation_service import expire_stale_reservations
from app.database import SessionLocal


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables on startup (use Alembic migrations in production)
    Base.metadata.create_all(bind=engine)
    # Sync stale loan/reservation statuses on every startup
    db = SessionLocal()
    try:
        overdue = sync_overdue_statuses(db)
        expired = expire_stale_reservations(db)
        if overdue or expired:
            print(f"[startup] Marked {overdue} loans overdue, expired {expired} reservations")
    finally:
        db.close()
    yield


app = FastAPI(
    title="LibraryHub API",
    description=(
        "A smart library circulation management system with role-based access, "
        "book reservations, overdue tracking, and fine calculation."
    ),
    version="1.0.0",
    contact={"name": "LibraryHub", "url": "https://github.com/yourusername/libraryhub-api"},
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(books.router)
app.include_router(loans.router)
app.include_router(reservations.router)
app.include_router(users.router)


@app.get("/", tags=["Health"])
def root():
    return {
        "service": "LibraryHub API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "ok",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
