# LibraryHub API

> A smart library circulation management system built with **Python · FastAPI · SQLAlchemy · SQLite/PostgreSQL**

[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## What Is This?

LibraryHub API is a **production-style REST API** for managing a library's book catalog, member accounts, circulation, reservations, and overdue fine calculation.

It was built to demonstrate backend engineering skills across:

- REST API design with FastAPI
- Role-based authentication with JWT
- Relational database design with SQLAlchemy ORM
- Business rule enforcement (loan limits, overdue detection, fine calculation)
- Automated testing with pytest
- Docker containerization
- Deployment-ready configuration

**Live docs (Swagger UI):** `http://localhost:8000/docs` after running locally.

---

## Features

### Core
- **Book catalog** — ISBN, title, author, genre, copy count, availability
- **Member accounts** — email/password registration, JWT authentication
- **Role-based access** — `librarian` vs `member` with enforced permissions
- **Borrow books** — enforces per-user loan limits (default: 5 books)
- **Return books** — updates availability and calculates overdue fines
- **Reservation / waitlist** — reserve unavailable books, auto-fulfilled on return

### Advanced
- **Overdue tracking** — loans automatically marked overdue; fine preview endpoint
- **Fine calculation** — configurable rate per day (default $0.50)
- **Search & filter** — full-text search by title/author/ISBN, filter by genre, availability; sort + paginate
- **Borrowing history** — per-user and global loan history
- **Startup sync** — overdue statuses and expired reservations synced on startup

### API Design
- OpenAPI / Swagger docs auto-generated at `/docs`
- ReDoc at `/redoc`
- Structured error responses with meaningful HTTP status codes
- Pagination on all list endpoints

---

## Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.12 | Most hired entry-level language; async-ready |
| Framework | FastAPI | Auto Swagger docs, Pydantic validation, modern async |
| ORM | SQLAlchemy 2.0 | Industry standard; works with SQLite and PostgreSQL |
| Auth | JWT (python-jose) + bcrypt | Industry standard authentication pattern |
| Database | SQLite (dev) / PostgreSQL (prod) | Zero-config locally; swap one env var for prod |
| Testing | pytest + httpx TestClient | Industry standard; in-memory DB for fast isolation |
| Deploy | Render / Railway / Fly.io | Free tier with PostgreSQL support |
| Containers | Docker + docker-compose | Reproducible environments |

---

## Quick Start

### Prerequisites
- Python 3.12+
- pip

### 1. Clone and install

```bash
git clone https://github.com/yourusername/libraryhub-api.git
cd libraryhub-api
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env if needed — defaults work for local SQLite development
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

The database (`libraryhub.db`) is created automatically on first start.

### 4. Seed sample data (optional)

```bash
python seed_data.py
```

This creates 4 users (1 librarian + 3 members) and 10 books.

### 5. Open the docs

```
http://localhost:8000/docs
```

---

## Docker

```bash
docker-compose up --build
```

Runs the API with hot-reload at `http://localhost:8000`.

---

## Running Tests

```bash
pytest -v
```

For coverage:

```bash
pytest --cov=app --cov-report=term-missing
```

Tests use an in-memory SQLite database — no cleanup needed.

---

## API Endpoints

### Authentication

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/auth/register` | Register a new account | Public |
| `POST` | `/auth/login` | Login, receive JWT | Public |

### Books

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `GET` | `/books/` | Search/filter/paginate catalog | Member+ |
| `GET` | `/books/{id}` | Get single book | Member+ |
| `POST` | `/books/` | Add a book | Librarian |
| `PATCH` | `/books/{id}` | Update book details | Librarian |
| `DELETE` | `/books/{id}` | Remove book | Librarian |

### Loans & Circulation

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/loans/` | Borrow a book | Member+ |
| `POST` | `/loans/{id}/return` | Return a book | Member+ |
| `GET` | `/loans/{id}/fine` | Preview current fine | Member+ |
| `GET` | `/loans/my/history` | My loan history | Member+ |
| `GET` | `/loans/` | All loans (filterable) | Librarian |

### Reservations

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `POST` | `/reservations/` | Reserve unavailable book | Member+ |
| `DELETE` | `/reservations/{id}` | Cancel reservation | Member+ |
| `GET` | `/reservations/my` | My reservations | Member+ |
| `GET` | `/reservations/` | All reservations | Librarian |

### Users

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| `GET` | `/users/me` | My profile | Member+ |
| `PATCH` | `/users/me` | Update my profile | Member+ |
| `GET` | `/users/` | All users | Librarian |
| `PATCH` | `/users/{id}/deactivate` | Deactivate user | Librarian |

---

## Example Usage

### Register and login

```bash
# Register a member
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "password": "alice1234", "full_name": "Alice"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -d "username=alice@example.com&password=alice1234"
# Returns: {"access_token": "eyJ...", "token_type": "bearer"}
```

### Borrow a book

```bash
curl -X POST http://localhost:8000/loans/ \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{"book_id": 1}'
```

### Reserve an unavailable book

```bash
curl -X POST http://localhost:8000/reservations/ \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{"book_id": 3}'
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | dev key | JWT signing secret — **change in production** |
| `DATABASE_URL` | `sqlite:///./libraryhub.db` | SQLite (dev) or PostgreSQL URL (prod) |
| `LOAN_DURATION_DAYS` | `14` | How long a member can hold a book |
| `MAX_LOANS_PER_USER` | `5` | Maximum simultaneous checkouts |
| `FINE_PER_DAY` | `0.50` | Overdue fine in dollars per day |
| `RESERVATION_EXPIRY_DAYS` | `3` | Days a reservation is held when book becomes available |

---

## Deployment (Render — Free Tier)

1. Push repo to GitHub
2. Create a new **Web Service** on [render.com](https://render.com)
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables in Render dashboard (especially `SECRET_KEY` and `DATABASE_URL`)
6. For PostgreSQL: create a free Render Postgres database and copy its URL into `DATABASE_URL`

---

## Project Structure

```
libraryhub-api/
├── app/
│   ├── main.py              # FastAPI app, middleware, router registration
│   ├── config.py            # Settings (pydantic-settings, reads .env)
│   ├── database.py          # SQLAlchemy engine, session, Base
│   ├── models/              # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── book.py
│   │   ├── loan.py
│   │   └── reservation.py
│   ├── schemas/             # Pydantic request/response schemas
│   │   ├── user.py
│   │   ├── book.py
│   │   ├── loan.py
│   │   └── reservation.py
│   ├── routers/             # FastAPI route handlers
│   │   ├── auth.py
│   │   ├── books.py
│   │   ├── loans.py
│   │   ├── reservations.py
│   │   └── users.py
│   ├── services/            # Business logic layer
│   │   ├── auth_service.py
│   │   ├── book_service.py
│   │   ├── loan_service.py
│   │   └── reservation_service.py
│   └── core/               # Cross-cutting concerns
│       ├── security.py      # JWT + bcrypt
│       └── dependencies.py  # Auth dependency injection
├── tests/
│   ├── conftest.py          # Shared fixtures, in-memory DB setup
│   ├── test_auth.py
│   ├── test_books.py
│   ├── test_loans.py
│   └── test_reservations.py
├── seed_data.py             # Sample data population script
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Database Schema

```
users          → id, email, full_name, hashed_password, role, is_active, created_at
books          → id, isbn, title, author, genre, description, published_year,
                 total_copies, available_copies, created_at, updated_at
loans          → id, book_id, user_id, borrowed_at, due_date, returned_at,
                 status (active/returned/overdue), fine_amount
reservations   → id, book_id, user_id, reserved_at, expires_at,
                 status (pending/fulfilled/cancelled/expired)
```

---

## Roadmap / Stretch Features

- [ ] Email notifications (SMTP via fastapi-mail) when reservation is ready
- [ ] Alembic database migrations
- [ ] Admin dashboard statistics endpoint (total loans, overdue count, popular books)
- [ ] Barcode/QR scan integration
- [ ] Rate limiting (slowapi)
- [ ] Redis caching for search results
- [ ] Frontend (React or plain HTML) connected to this API

---

## License

MIT — free to use and adapt.
