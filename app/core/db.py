"""SQLAlchemy 2.x engine, declarative base, and session factory."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Engine, MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Stable constraint names keep Alembic migrations deterministic across databases.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base for every ORM model in the modular monolith."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def create_db_engine(database_url: str, *, echo: bool = False) -> Engine:
    """Create an engine for the configured database URL.

    SQLite is used for local development and fast tests; PostgreSQL is authoritative in
    production. SQLite-specific options stay in this factory so application code remains
    portable.
    """
    options: dict[str, Any] = {"echo": echo, "pool_pre_ping": True}
    if database_url.startswith("sqlite"):
        options["connect_args"] = {"check_same_thread": False}
    return create_engine(database_url, **options)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Build a session factory bound to a single engine."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
