"""
Security helpers: password hashing and JWT tokens.

- Passwords are hashed with bcrypt (via passlib) — never stored in plain text.
- JWT tokens are signed with SECRET_KEY (from .env) and carry the user's
  id + role, so every protected route can identify "who is calling" and
  "what are they allowed to do" without hitting the database every time
  (though we still re-check the DB for freshness — see dependencies.py).
"""
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Turn a plain-text password into a secure bcrypt hash."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a login attempt's password against the stored hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """
    Build a signed JWT. `data` typically contains {"sub": user_id, "role": role}.
    `sub` (subject) is the JWT-standard claim for "who this token belongs to".
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict | None:
    """
    Verify a JWT's signature and expiry, and return its payload.
    Returns None if the token is invalid/expired/tampered with.
    """
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError:
        return None
