"""API tests run on real migrations: SQLite by default, PostgreSQL in CI (TEST_DATABASE_URL)."""

import os
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

_folder = tempfile.mkdtemp(prefix="scam-shield-test-")
os.environ["ENVIRONMENT"] = "test"
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", f"sqlite:///{Path(_folder, 'test.db').as_posix()}"
)
os.environ["ALLOWED_ORIGINS"] = "http://localhost:3000"

from alembic.config import Config
from fastapi.testclient import TestClient

from alembic import command
from app.core.rate_limit import limiter
from app.db.models import Base
from app.db.session import get_engine
from app.main import app


@pytest.fixture(scope="session")
def migrated() -> None:
    command.upgrade(Config(Path(__file__).parent.parent / "alembic.ini"), "head")


@pytest.fixture
def client(migrated: None) -> Iterator[TestClient]:
    limiter.reset()
    with get_engine().begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
    # An unexpected error should reach the test as a 500 response, as it would in production.
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
