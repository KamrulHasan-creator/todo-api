"""
Business logic for registration & login.

Kept separate from the router so the HTTP layer (routers/auth.py)
stays thin — routers just parse the request and call these functions.
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User, UserRole
from app.schemas.user import UserCreate
from app.schemas.auth import LoginRequest


def register_user(db: Session, payload: UserCreate) -> User:
    # Prevent duplicate accounts.
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    # Role is ALWAYS "user" here — it is never read from the request body,
    # so nobody can register themselves as admin/super_admin.
    new_user = User(
        name=payload.name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=UserRole.user,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def login_user(db: Session, payload: LoginRequest) -> str:
    user = db.query(User).filter(User.email == payload.email).first()

    # Same error message whether the email doesn't exist or the password
    # is wrong — this avoids leaking which emails are registered.
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    # The token carries the user's id (as "sub") and role, so later
    # requests can be authorized without an extra DB query for the role.
    access_token = create_access_token(data={"sub": str(user.id), "role": user.role.value})
    return access_token
