"""F-002 Red: Alembic revision 0002_identity and its rollback."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import Engine

PROJECT_ROOT = Path(__file__).resolve().parents[3]
IDENTITY_TABLES = {
    "identity_user",
    "identity_session",
    "identity_token",
    "identity_email_outbox",
    "identity_rate_limit",
    "identity_auth_event",
}


def _config(url: str) -> Config:
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", url)
    return config


def _tables(engine: Engine) -> set[str]:
    with engine.connect() as connection:
        return set(inspect(connection).get_table_names())


def test_upgrade_head_creates_all_identity_tables(tmp_path: Path) -> None:
    url = f"sqlite+pysqlite:///{tmp_path / 'migration.db'}"
    command.upgrade(_config(url), "head")

    engine = create_engine(url)
    try:
        assert _tables(engine) >= IDENTITY_TABLES
        assert "alembic_version" in _tables(engine)
    finally:
        engine.dispose()


def test_downgrade_0001_removes_identity_tables_but_keeps_f001_schema(tmp_path: Path) -> None:
    url = f"sqlite+pysqlite:///{tmp_path / 'migration.db'}"
    config = _config(url)
    command.upgrade(config, "head")

    engine = create_engine(url)
    try:
        assert "identity_user" in _tables(engine)
        command.downgrade(config, "0001")
        assert not (IDENTITY_TABLES & _tables(engine))
        assert "alembic_version" in _tables(engine)
    finally:
        engine.dispose()
