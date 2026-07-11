from typing import Generator
from app.core.db import SessionLocal

def get_db() -> Generator:
    """Dependency injection helper to yield database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
