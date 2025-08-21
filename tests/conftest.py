"""
Pytest configuration and fixtures for testing.
"""

import os
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Set testing environment
os.environ["TESTING"] = "true"

from app.database import Base, get_db
from app.main import app

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def db() -> Generator[Session, None, None]:
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db: Session) -> TestClient:
    """Create a test client with fresh database."""
    return TestClient(app)


@pytest.fixture
def sample_task_data():
    """Sample task data for testing."""
    return {
        "name": "Test Task",
        "description": "This is a test task description",
        "status": "created",
    }


@pytest.fixture
def multiple_task_data():
    """Multiple sample tasks for testing pagination."""
    return [
        {"name": "Task 1", "description": "First task", "status": "created"},
        {"name": "Task 2", "description": "Second task", "status": "in_progress"},
        {"name": "Task 3", "description": "Third task", "status": "completed"},
        {"name": "Task 4", "description": "Fourth task", "status": "created"},
    ]
