"""Shared pytest configuration for authentication flow tests.

This file makes the FastAPI app use a disposable SQLite database so the
authentication suite can run without a live PostgreSQL instance.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from starlette.testclient import TestClient


# Point the application at a local test database before importing app modules.
TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
TEST_DB_PATH = TESTS_DIR / ".test_auth.db"

if TEST_DB_PATH.exists():
    TEST_DB_PATH.unlink()

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH.as_posix()}"
os.environ["JWT_SECRET_KEY"] = "test-secret-key"

# Ensure backend imports resolve when pytest runs from the repository root.
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db.base import Base
from app.db.session import engine
from app.main import app


@pytest.fixture(scope="session")
def client() -> TestClient:
    """Return a shared TestClient backed by the test database."""

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def reset_database() -> None:
    """Reset the schema around every test so each case starts clean.

    The auth tests insert users and generate tokens, so isolation keeps the
    failure cases independent from the success cases.
    """

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)