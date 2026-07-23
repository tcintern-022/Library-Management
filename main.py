"""
main.py
-------
FastAPI application entry point. Defines the API routes and wires them
up to the database via the crud.py functions and auth.py for security.

Run with:
    uvicorn main:app --reload
"""

from datetime import timedelta
from typing import List

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import auth
import crud
import models
import schemas
from config import ACCESS_TOKEN_EXPIRE_MINUTES
from database import engine, get_db

# Create all tables on startup (no-op if they already exist).
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Book API",
    description="A CRUD API for managing books, backed by SQLite, with JWT authentication.",
    version="2.0.0",
)


# ==================== AUTH ROUTES ====================

@app.post("/signup", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new user. Username must be unique."""
    existing_user = crud.get_user_by_username(db, user.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered.",
        )
    hashed_password = auth.hash_password(user.password)
    return crud.create_user(db, username=user.username, hashed_password=hashed_password)


@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Log in with username + password (OAuth2 password flow / form data,
    not JSON — this is what lets Swagger's "Authorize" button work).
    Returns a JWT access token on success.
    """
    user = crud.get_user_by_username(db, form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth.create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return schemas.Token(access_token=access_token)


@app.get("/me", response_model=schemas.UserResponse)
def read_current_user(current_user: models.User = Depends(auth.get_current_user)):
    """Protected route: returns the profile of whoever's token is sent."""
    return current_user


# ==================== BOOK ROUTES ====================

@app.post("/books", response_model=schemas.BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(
    book: schemas.BookCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """Create a new book (requires login). The book is linked to the logged-in user."""
    existing = crud.get_book(db, book.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Book with id {book.id} already exists.",
        )
    return crud.create_book(db, book, owner_id=current_user.id)


@app.get("/books", response_model=List[schemas.BookResponse])
def read_books(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all books (public — no login required)."""
    return crud.get_books(db, skip=skip, limit=limit)


@app.get("/books/{book_id}", response_model=schemas.BookResponse)
def read_book(book_id: int, db: Session = Depends(get_db)):
    """Get a single book by id (public — no login required)."""
    db_book = crud.get_book(db, book_id)
    if db_book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return db_book


@app.put("/books/{book_id}", response_model=schemas.BookResponse)
def update_book(
    book_id: int,
    book: schemas.BookUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """Update a book (requires login). Only the book's owner may update it."""
    db_book = crud.get_book(db, book_id)
    if db_book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    if db_book.owner_id is not None and db_book.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this book.",
        )
    return crud.update_book(db, book_id, book)


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """Delete a book (requires login). Only the book's owner may delete it."""
    db_book = crud.get_book(db, book_id)
    if db_book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    if db_book.owner_id is not None and db_book.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this book.",
        )
    crud.delete_book(db, book_id)
    return None
