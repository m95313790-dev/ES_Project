"""Settings behavior for the foundation layer."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from app.core.config import Settings
from pydantic import ValidationError


@pytest.fixture()
def clean_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Isolate a test from the developer's shell and .env file."""
    for name in list(os.environ):
        if name.startswith("LIBRARY_"):
            monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_defaults_are_development_friendly(clean_env: Path) -> None:
    settings = Settings()

    assert settings.environment == "development"
    assert settings.debug is False
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.database_url == "sqlite+pysqlite:///./library_dev.db"
    assert settings.timezone == "Asia/Tehran"


def test_library_prefixed_environment_variables_override_defaults(
    clean_env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LIBRARY_ENVIRONMENT", "test")
    monkeypatch.setenv("LIBRARY_DATABASE_URL", "sqlite+pysqlite:///:memory:")
    monkeypatch.setenv("LIBRARY_TIMEZONE", "UTC")
    monkeypatch.setenv("LIBRARY_DEBUG", "true")

    settings = Settings()

    assert settings.environment == "test"
    assert settings.database_url == "sqlite+pysqlite:///:memory:"
    assert settings.timezone == "UTC"
    assert settings.debug is True


def test_dotenv_file_is_loaded_when_present(clean_env: Path) -> None:
    (clean_env / ".env").write_text(
        "LIBRARY_ENVIRONMENT=test\nLIBRARY_TIMEZONE=Europe/Berlin\n",
        encoding="utf-8",
    )

    settings = Settings()

    assert settings.environment == "test"
    assert settings.timezone == "Europe/Berlin"


def test_unknown_timezone_is_rejected(clean_env: Path) -> None:
    with pytest.raises(ValidationError, match="Unknown IANA timezone"):
        Settings(timezone="Mars/Olympus_Mons")


def test_unknown_environment_is_rejected(clean_env: Path) -> None:
    with pytest.raises(ValidationError):
        Settings(environment="staging")  # type: ignore[arg-type]


def test_blank_database_url_is_rejected(clean_env: Path) -> None:
    with pytest.raises(ValidationError, match="database_url"):
        Settings(database_url="   ")
