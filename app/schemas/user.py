"""
Pydantic schemas for user registration & user data shown in responses.
"""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    # Minimum 8 characters keeps things simple for a beginner project;
    # tighten this later if you want (uppercase/number/symbol rules etc).
    password: str = Field(..., min_length=8, max_length=128)


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    created_at: datetime

    class Config:
        from_attributes = True  # lets Pydantic read data straight from the SQLAlchemy model


class UserBasic(BaseModel):
    """A trimmed-down user shape used when nesting inside Task/Comment responses."""
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True
