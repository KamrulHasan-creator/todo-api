"""
Database setup.

Creates the SQLAlchemy engine + session factory, and exposes a
`get_db` dependency that FastAPI routes use to talk to the database.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

# `check_same_thread` is only needed for SQLite (it lets FastAPI use the
# same connection across the request's async event loop). It's ignored
# automatically if you switch to PostgreSQL.
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}

engine = create_engine(settings.database_url, connect_args=connect_args)

# Each request gets its own database session from this factory.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# All SQLAlchemy models inherit from this Base so Alembic/SQLAlchemy
# knows about their tables.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency: opens a DB session for the request and always
    closes it afterwards, even if an error happens.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
