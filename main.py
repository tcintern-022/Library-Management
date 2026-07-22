"""
main.py
-------
FastAPI application entry point. Defines the API routes and wires them
up to the database via the crud.py functions.

Run with:
    uvicorn main:app --reload
"""

from typing import List

from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import engine, get_db

# Create all tables on startup (no-op if they already exist).
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Book API",
    description="A simple CRUD API for managing books, backed by SQLite.",
    version="1.0.0",
)


@app.post("/books", response_model=schemas.BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    """Create a new book. Fails with 400 if the id already exists."""
    existing = crud.get_book(db, book.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Book with id {book.id} already exists.",
        )
    return crud.create_book(db, book)


@app.get("/books", response_model=List[schemas.BookResponse])
def read_books(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all books (supports pagination via skip/limit)."""
    return crud.get_books(db, skip=skip, limit=limit)


@app.get("/books/{book_id}", response_model=schemas.BookResponse)
def read_book(book_id: int, db: Session = Depends(get_db)):
    """Get a single book by id."""
    db_book = crud.get_book(db, book_id)
    if db_book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return db_book


@app.put("/books/{book_id}", response_model=schemas.BookResponse)
def update_book(book_id: int, book: schemas.BookUpdate, db: Session = Depends(get_db)):
    """Update an existing book (partial update supported)."""
    db_book = crud.update_book(db, book_id, book)
    if db_book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return db_book


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Delete a book by id."""
    db_book = crud.delete_book(db, book_id)
    if db_book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return None
