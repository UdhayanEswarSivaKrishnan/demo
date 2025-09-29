"""Database configuration and session management."""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from config import settings

DATABASE_URL = settings.DATABASE_URL
engine = create_engine(settings.db_url, pool_pre_ping=True,future=True,)
SessionLocal = sessionmaker(autocommit=False,autoflush=False,bind=engine, future=True)
Base = declarative_base()


def get_db():
    """Dependency to get DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def startup_event():
    from sqlalchemy.exc import OperationalError
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))  # Simple test query
        db.close()
        print("Database connection successful.")
    except OperationalError as e:
        print("Database connection failed:", e)


