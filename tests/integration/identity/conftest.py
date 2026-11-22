"""Fixtures for F-002 identity integration tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from app.core.config import Settings
from app.main import create_app
from fastapi import FastAPI
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class FakeEmailSender:
    """In-memory replacement for the SMTP adapter; records intended messages."""

    def __init__(self) -> None:
        self.messages: list[dict[str, object]] = []

    def send(self, *, recipient: str, template: str, payload: dict[str, object]) -> None:
        self.messages.append({"recipient": recipient, "template": template, "payload": payload})


@pytest.fixture()
def app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    monkeypatch.setenv("LIBRARY_JWT_SECRET", "a" * 32)
    settings = Settings(
        _env_file=None,
        environment="test",
        database_url=f"sqlite+pysqlite:///{tmp_path / 'identity.db'}",
    )
    application = create_app(settings)
    application.state.email_sender = FakeEmailSender()

    alembic_config = Config(str(PROJECT_ROOT / "alembic.ini"))
    alembic_config.set_main_option("sqlalchemy.url", settings.database_url)
    command.upgrade(alembic_config, "head")
    return application


@pytest.fixture()
def client(app: FastAPI) -> TestClient:
    with TestClient(app) as test_client:
        yield test_client
