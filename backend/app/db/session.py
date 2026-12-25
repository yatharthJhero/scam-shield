from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache
def get_engine() -> Engine:
    url = get_settings().database_url
    # hide_parameters keeps user data out of database error messages.
    if url.startswith("sqlite"):
        engine = create_engine(url, hide_parameters=True, connect_args={"check_same_thread": False})

        @event.listens_for(engine, "connect")
        def configure_sqlite(connection, _record) -> None:  # type: ignore[no-untyped-def]
            connection.execute("PRAGMA foreign_keys=ON")
            # Without write-ahead logging, a few users at once wait seconds for the file lock.
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA synchronous=NORMAL")

        return engine
    # The free database sleeps when idle, so test a connection before using it.
    return create_engine(
        url, hide_parameters=True, pool_pre_ping=True, pool_size=3, max_overflow=2, pool_recycle=240,
        connect_args={"connect_timeout": 10},
    )  # fmt: skip


@lru_cache
def _session_factory() -> sessionmaker[Session]:
    return sessionmaker(get_engine(), expire_on_commit=False)


def get_db() -> Iterator[Session]:
    with _session_factory()() as session:
        yield session


def new_session() -> Session:
    return _session_factory()()
