"""
User table.

Every user has a role (`user`, `admin`, `super_admin`) that controls
what they're allowed to do — see app/core/dependencies.py for how the
role is enforced on each route.
"""
import enum

from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class UserRole(str, enum.Enum):
    user = "user"
    admin = "admin"
    super_admin = "super_admin"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    # Every new registration gets "user" by default (enforced in the
    # service layer, never trusted from the request body).
    role = Column(Enum(UserRole), default=UserRole.user, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # One user -> many tasks. `cascade="all, delete-orphan"` means if a
    # user is deleted, their tasks go with them (keeps the DB consistent).
    tasks = relationship("Task", back_populates="owner", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="author", cascade="all, delete-orphan")
