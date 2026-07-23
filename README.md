# Book API (FastAPI + SQLite + JWT Auth)

A CRUD API for managing books, backed by a persistent SQLite database via SQLAlchemy,
secured with JWT authentication.

## Project structure

```
book-api/
├── main.py          # FastAPI app + routes (auth + books)
├── auth.py           # Password hashing, JWT creation/verification, current-user dependency
├── config.py          # Secret key, algorithm, token expiry settings
├── database.py       # SQLAlchemy engine/session setup
├── models.py         # ORM table definitions (User, Book)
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
- **Passwords** are hashed with bcrypt (via passlib) — plaintext passwords are
  never stored.
- **JWTs** are signed with HS256 and expire after 30 minutes (`config.py`).
- **Protected routes**: `POST /books`, `PUT /books/{id}`, `DELETE /books/{id}`,
  and `GET /me` all require a valid `Authorization: Bearer <token>` header.
  `GET /books` and `GET /books/{id}` remain public.
- **Book ownership (bonus)**: every book created is linked to the logged-in
  user via `owner_id`. Only the owner can update or delete their own book
  (`403 Forbidden` otherwise).

## Auth flow

1. `POST /signup` — create an account (`username`, `password`).
2. `POST /login` — exchange username/password for a JWT `access_token`.
3. Send `Authorization: Bearer <access_token>` on protected routes.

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

| Method | Path            | Auth required?      | Description             |
|--------|-----------------|----------------------|---------------------------|
| POST   | /signup         | No                   | Register a new user       |
| POST   | /login          | No                   | Log in, get a JWT token   |
| GET    | /me             | Yes                  | Get current user profile  |
| POST   | /books          | Yes                  | Create a book (owned by you) |
| GET    | /books          | No                   | List all books            |
| GET    | /books/{id}     | No                   | Get a single book          |
| PUT    | /books/{id}     | Yes (owner only)     | Update a book               |
| DELETE | /books/{id}     | Yes (owner only)     | Delete a book               |

### Example: sign up, log in, create a book

```bash
# 1. Sign up
curl -X POST http://127.0.0.1:8000/signup \
  -H "Content-Type: application/json" \
  -d '{"username": "mahad", "password": "strongpassword123"}'

# 2. Log in (note: form data, not JSON)
curl -X POST http://127.0.0.1:8000/login \
  -d "username=mahad&password=strongpassword123"
# → {"access_token": "eyJ...", "token_type": "bearer"}

# 3. Use the token on a protected route
curl -X POST http://127.0.0.1:8000/books \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <paste_access_token_here>" \
  -d '{"id": 1, "title": "The Hobbit", "author": "J.R.R. Tolkien", "genre": "Fantasy", "published_year": 1937}'
```
