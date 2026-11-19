"""Foundation endpoints: liveness, readiness, dependency wiring, error envelope."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import pytest
from app.api.deps import get_db_session
from app.core.config import Settings
from app.main import create_app
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session


def _test_app(tmp_path: Path) -> FastAPI:
    settings = Settings(
        _env_file=None,
        environment="test",
        database_url=f"sqlite+pysqlite:///{tmp_path / 'foundation-test.db'}",
    )
    return create_app(settings)


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    with TestClient(_test_app(tmp_path)) as test_client:
        yield test_client


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_reports_database_ok(client: TestClient) -> None:
    response = client.get("/api/v1/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ok"}


def test_ready_returns_503_without_leaking_details(tmp_path: Path) -> None:
    app = _test_app(tmp_path)

    def broken_session_factory() -> None:
        raise OperationalError(
            "SELECT 1",
            {},
            Exception("postgresql://library:supersecret@db.internal/library is unreachable"),
        )

    app.state.session_factory = broken_session_factory

    with TestClient(app) as test_client:
        response = test_client.get("/api/v1/ready")

    assert response.status_code == 503
    body = response.json()
    assert body["error"]["code"] == "database_unavailable"
    assert "supersecret" not in response.text
    assert "postgresql" not in response.text
    assert "Traceback" not in response.text


def test_unknown_route_uses_error_envelope(client: TestClient) -> None:
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "not_found"
    assert isinstance(body["error"]["message"], str)


def test_validation_error_uses_error_envelope(tmp_path: Path) -> None:
    app = _test_app(tmp_path)

    @app.get("/probe")
    def probe(limit: int) -> dict[str, int]:
        return {"limit": limit}

    with TestClient(app) as test_client:
        response = test_client.get("/probe", params={"limit": "not-a-number"})

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["details"]
    assert all("loc" in detail and "msg" in detail for detail in body["error"]["details"])


def test_request_scoped_session_dependency_resolves(tmp_path: Path) -> None:
    app = _test_app(tmp_path)

    @app.get("/probe/session")
    def probe_session(session: Annotated[Session, Depends(get_db_session)]) -> dict[str, str]:
        session.execute(text("SELECT 1"))
        return {"status": "ok"}

    with TestClient(app) as test_client:
        response = test_client.get("/probe/session")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
