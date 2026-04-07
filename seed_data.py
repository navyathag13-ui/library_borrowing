"""
Seed script — populates LibraryHub with realistic sample data.

Usage:
    python seed_data.py

Run AFTER the database tables have been created (i.e. after starting the server once,
or after running `alembic upgrade head`).
"""
from app.database import SessionLocal, Base, engine
from app.models.user import User, UserRole
from app.models.book import Book
from app.core.security import hash_password

Base.metadata.create_all(bind=engine)

USERS = [
    {"email": "librarian@libraryhub.io", "full_name": "Sarah Chen", "password": "lib123456", "role": UserRole.librarian},
    {"email": "alice@example.com", "full_name": "Alice Johnson", "password": "alice123", "role": UserRole.member},
    {"email": "bob@example.com", "full_name": "Bob Smith", "password": "bob12345", "role": UserRole.member},
    {"email": "carol@example.com", "full_name": "Carol White", "password": "carol123", "role": UserRole.member},
]

BOOKS = [
    {"isbn": "9780141439518", "title": "Great Expectations", "author": "Charles Dickens", "genre": "Classic Fiction", "published_year": 1861, "total_copies": 3, "description": "An orphan named Pip grows up with grand ambitions."},
    {"isbn": "9780743273565", "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "genre": "Classic Fiction", "published_year": 1925, "total_copies": 4, "description": "The Jazz Age through the eyes of Nick Carraway."},
    {"isbn": "9780061964978", "title": "To Kill a Mockingbird", "author": "Harper Lee", "genre": "Classic Fiction", "published_year": 1960, "total_copies": 2, "description": "A story of racial injustice and loss of innocence."},
    {"isbn": "9780679720201", "title": "Crime and Punishment", "author": "Fyodor Dostoevsky", "genre": "Philosophical Fiction", "published_year": 1866, "total_copies": 2, "description": "A troubled student commits a crime and faces its psychological aftermath."},
    {"isbn": "9780385333481", "title": "The Hitchhiker's Guide to the Galaxy", "author": "Douglas Adams", "genre": "Science Fiction", "published_year": 1979, "total_copies": 5, "description": "The answer to life, the universe, and everything."},
    {"isbn": "9780062316097", "title": "The Alchemist", "author": "Paulo Coelho", "genre": "Fiction", "published_year": 1988, "total_copies": 3, "description": "A shepherd boy's journey to find his personal legend."},
    {"isbn": "9780307277671", "title": "No Country for Old Men", "author": "Cormac McCarthy", "genre": "Crime Fiction", "published_year": 2005, "total_copies": 2, "description": "A hunter stumbles on a drug deal gone wrong in West Texas."},
    {"isbn": "9780525559474", "title": "The Midnight Library", "author": "Matt Haig", "genre": "Contemporary Fiction", "published_year": 2020, "total_copies": 4, "description": "A library between life and death holds books of unlived lives."},
    {"isbn": "9781982173531", "title": "Clean Code", "author": "Robert C. Martin", "genre": "Technology", "published_year": 2008, "total_copies": 2, "description": "Best practices for writing maintainable software."},
    {"isbn": "9780201633610", "title": "Design Patterns", "author": "Gang of Four", "genre": "Technology", "published_year": 1994, "total_copies": 2, "description": "The classic patterns of reusable object-oriented design."},
]


def seed():
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            print("Database already seeded. Skipping.")
            return

        print("Seeding users...")
        for u in USERS:
            user = User(
                email=u["email"],
                full_name=u["full_name"],
                hashed_password=hash_password(u["password"]),
                role=u["role"],
            )
            db.add(user)

        print("Seeding books...")
        for b in BOOKS:
            book = Book(
                isbn=b["isbn"],
                title=b["title"],
                author=b["author"],
                genre=b["genre"],
                published_year=b["published_year"],
                total_copies=b["total_copies"],
                available_copies=b["total_copies"],
                description=b.get("description"),
            )
            db.add(book)

        db.commit()
        print(f"\nDone! Seeded {len(USERS)} users and {len(BOOKS)} books.")
        print("\nLogin credentials:")
        for u in USERS:
            print(f"  {u['role'].value:10} | {u['email']:30} | password: {u['password']}")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
