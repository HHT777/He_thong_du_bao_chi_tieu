"""SQLite engine factory with foreign-key enforcement."""

import os

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker


def make_engine(database_url: str | None = None) -> Engine:
    """BR01, BR19: create an engine that enforces declared SQLite foreign keys."""
    url = database_url or os.getenv("BUDGET_DATABASE_URL", "sqlite:///budget.db")
    engine = create_engine(url)
    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, _record):
            connection.execute("PRAGMA foreign_keys=ON")

    return engine


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    """BR19: provide short-lived sessions for owner-filtered services in Stage B."""
    return sessionmaker(bind=engine, expire_on_commit=False)
