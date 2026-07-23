"""
auth.py
-------
All authentication logic lives here, kept separate from main.py:
  - Password hashing (passlib + bcrypt)
  - JWT creation and decoding (python-jose)
  - get_current_user: FastAPI dependency that protects routes

How it fits together:
  1. /signup hashes the password and stores the user.
  2. /login verifies the password and returns a signed JWT.
  3. Protected routes depend on get_current_user, which reads the
     "Authorization: Bearer <token>" header, decodes it, and looks up
     the user in the database. If anything is wrong, it raises 401.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

import crud
import schemas
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from database import get_db

# --- Password hashing ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# --- JWT creation ---
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# tokenUrl points FastAPI's Swagger "Authorize" button at our /login route.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    """
    Dependency used on protected routes. Decodes the JWT from the
    Authorization header, validates it, and returns the matching User
    from the database. Raises 401 for any failure (missing/invalid/
    expired token, or user no longer exists).
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except JWTError:
        # Covers invalid signature, malformed token, AND expired tokens
        # (python-jose raises ExpiredSignatureError, a subclass of JWTError).
        raise credentials_exception

    user = crud.get_user_by_username(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user
