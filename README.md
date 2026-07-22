# Book API (FastAPI + SQLite)

A CRUD API for managing books, backed by a persistent SQLite database via SQLAlchemy.

## Project structure

```
book-api/
├── main.py          # FastAPI app + routes
├── database.py       # SQLAlchemy engine/session setup
├── models.py         # ORM table definition (Book)
├── schemas.py         # Pydantic request/response models
├── crud.py           # Database query functions
├── requirements.txt
└── .gitignore
```

## Design notes

- **Book IDs are client-provided** (not auto-incremented). `POST /books` returns
  `400 Bad Request` if the id already exists.
- **`created_at`** is set automatically by the database on insert.
- SQLite database file (`books.db`) is created automatically on first run and
  is git-ignored.

## Setup

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

Visit http://127.0.0.1:8000/docs for interactive Swagger docs.

## Endpoints

| Method | Path            | Description          |
|--------|-----------------|-----------------------|
| POST   | /books          | Create a book         |
| GET    | /books          | List all books        |
| GET    | /books/{id}     | Get a single book      |
| PUT    | /books/{id}     | Update a book          |
| DELETE | /books/{id}     | Delete a book          |

### Example: create a book

```bash
curl -X POST http://127.0.0.1:8000/books \
  -H "Content-Type: application/json" \
  -d '{"id": 1, "title": "The Hobbit", "author": "J.R.R. Tolkien", "genre": "Fantasy", "published_year": 1937}'
```
