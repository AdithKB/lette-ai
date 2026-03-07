import pytest
import uuid
from typing import Generator
import sqlalchemy
import sqlalchemy.pool
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

import os
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///./test.db"
os.environ["LANGFUSE_ENABLED"] = "false"

from backend.app.core.config import get_settings
from backend.app.db.base import Base
from backend.app.db import models  # noqa: F401
from backend.app.main import app
from backend.app.api.dependencies import get_db

settings = get_settings()

@pytest.fixture(scope="session")
def engine():
    # Use SQLite file for tests to avoid background tasks creating empty DBs
    database_url = "sqlite+pysqlite:///./test.db"
    engine = create_engine(database_url, connect_args={"check_same_thread": False}, poolclass=sqlalchemy.pool.StaticPool)
    return engine

@pytest.fixture(scope="session")
def tables(engine):
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db(engine, tables) -> Session:
    connection = engine.connect()
    transaction = connection.begin()
    session_factory = sessionmaker(bind=connection)
    session = session_factory()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    # Override get_db for all routes
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
def mock_llm():
    with patch("backend.app.workflows.triage.nodes.get_model") as mock_get_model:
        mock_chat_model = MagicMock()
        mock_get_model.return_value = mock_chat_model
        
        # Default structured output for triage
        mock_structured = MagicMock()
        mock_chat_model.with_structured_output.return_value = mock_structured
        
        yield {
            "model": mock_chat_model,
            "structured": mock_structured,
            "get_model": mock_get_model
        }
