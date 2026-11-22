"""Alembic migration round-trip against SQLite."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BASELINE_REVISION = "0001"
HEAD_REVISION = "0002_identity"


def _alembic_config(database_path: Path) -> Config:
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", f"sqlite+pysqlite:///{database_path}")
    return config


def _current_revision(database_path: Path) -> str | None:
    engine = create_engine(f"sqlite+pysqlite:///{database_path}")
    try:
        with engine.connect() as connection:
            return connection.execute(
                text("SELECT version_num FROM alembic_version")
            ).scalar_one_or_none()
    finally:
        engine.dispose()


def test_upgrade_head_reaches_latest_revision(tmp_path: Path) -> None:
    database_path = tmp_path / "migrations.db"

    command.upgrade(_alembic_config(database_path), "head")

    assert _current_revision(database_path) == HEAD_REVISION


def test_downgrade_base_is_supported_and_repeatable(tmp_path: Path) -> None:
    database_path = tmp_path / "migrations.db"
    config = _alembic_config(database_path)

    command.upgrade(config, "head")
    command.downgrade(config, "base")
    assert _current_revision(database_path) is None

    command.upgrade(config, "head")
    assert _current_revision(database_path) == HEAD_REVISION


def test_downgrade_to_baseline_then_upgrade_round_trip(tmp_path: Path) -> None:
    """The F-002 head must downgrade to the F-001 baseline and upgrade back cleanly."""
    database_path = tmp_path / "migrations.db"
    config = _alembic_config(database_path)

    command.upgrade(config, "head")
    assert _current_revision(database_path) == HEAD_REVISION

    command.downgrade(config, BASELINE_REVISION)
    assert _current_revision(database_path) == BASELINE_REVISION

    command.upgrade(config, "head")
    assert _current_revision(database_path) == HEAD_REVISION
