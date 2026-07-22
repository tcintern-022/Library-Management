"""
database.py
-----------
Sets up the SQLite database connection and SQLAlchemy session machinery.
Everything else in the app (models.py, crud.py, main.py) imports from here.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite database file will be created in the project root as "books.db"
SQLALCHEMY_DATABASE_URL = "sqlite:///./books.db"

# check_same_thread=False is needed only for SQLite, since FastAPI can use
# a single request across different threads.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Each instance of SessionLocal will be a database session.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that our ORM models will inherit from.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a database session and
    guarantees it is closed after the request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
