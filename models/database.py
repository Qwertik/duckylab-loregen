"""
Database engine and session management.
"""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config import DATABASE_URL


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""

    pass


# Create engine with SQLite-specific settings
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL debugging
    connect_args={"check_same_thread": False},  # Required for SQLite with threads
)

# Session factory
# expire_on_commit=False keeps objects accessible after session closes
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def init_db() -> None:
    """
    Initialize the database by creating all tables.

    Call this once at application startup.
    """
    # Import all models to ensure they're registered with Base
    from models import (
        Campaign,
        LoreSpine,
        SpineField,
        Bubble,
        BubbleField,
        Door,
        DoorField,
        Faction,
        FactionField,
        POI,
        POIField,
        NPC,
        NPCField,
    )

    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.

    Usage:
        with get_session() as session:
            campaign = session.query(Campaign).first()

    Automatically handles commit/rollback and session cleanup.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_session_dependency() -> Generator[Session, None, None]:
    """
    Session dependency for use with dependency injection.

    Useful if we later add FastAPI or similar.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
