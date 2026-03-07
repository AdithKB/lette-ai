from functools import lru_cache
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from fastapi import Depends

from backend.app.core.config import get_settings
from backend.app.db.session import SessionLocal
from backend.app.db import repositories


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_repository(repo_type):
    def _get_repo(db: Session = Depends(get_db)):
        return repo_type(db)
    return _get_repo


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    settings = get_settings()
    return create_engine(settings.database_url, pool_pre_ping=True)


def reset_engine_cache() -> None:
    """Test helper to force engine recreation after env changes."""
    get_engine.cache_clear()


def is_database_ready() -> bool:
    try:
        engine = get_engine()
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except (SQLAlchemyError, OSError, ImportError):
        return False
