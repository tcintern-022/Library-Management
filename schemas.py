"""
schemas.py
----------
Pydantic models used for request validation and response serialization.
These are separate from the SQLAlchemy models in models.py on purpose:
schemas.py = "shape of the JSON", models.py = "shape of the DB table".
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, example="The Hobbit")
    author: str = Field(..., min_length=1, example="J.R.R. Tolkien")
    genre: Optional[str] = Field(None, example="Fantasy")
    published_year: Optional[int] = Field(None, example=1937)


class BookCreate(BookBase):
    """Schema used when creating a book. Client supplies the id."""
    id: int = Field(..., example=1)


class BookUpdate(BaseModel):
    """Schema used for updates. All fields optional (partial update)."""
    title: Optional[str] = None
    author: Optional[str] = None
    genre: Optional[str] = None
    published_year: Optional[int] = None


class BookResponse(BookBase):
    id: int
    created_at: datetime
    owner_id: Optional[int] = None

    class Config:
        from_attributes = True  # allows returning SQLAlchemy objects directly


# ---------- Auth schemas ----------

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, example="mahad")
    password: str = Field(..., min_length=6, example="strongpassword123")


class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None
