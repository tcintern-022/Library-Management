"""
models.py
---------
SQLAlchemy ORM models (the actual database table definitions).
"""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from database import Base


class Book(Base):
    __tablename__ = "books"

    # Client supplies the id themselves (per project requirement), so it's
    # just a plain (non auto-increment) primary key column.
    id = Column(Integer, primary_key=True, index=True, autoincrement=False)
    title = Column(String, nullable=False, index=True)
    author = Column(String, nullable=False)
    genre = Column(String, nullable=True)
    published_year = Column(Integer, nullable=True)

    # Bonus: timestamp set automatically by the database on insert.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
