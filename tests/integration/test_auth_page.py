"""F-017: browser entry points now use the Vue SPA instead of the F-016 static page."""

from __future__ import annotations

from pathlib import Path

import pytest
from app.core.config import Settings
from app.main import create_app
from fastapi.testclient import TestClient

DEV_URL = "http://localhost:5173"


def _settings(tmp_path: Path, **overrides: object) -> Settings:
    values: dict[str, object] = {
        "environment": "test",
        "database_url": f"sqlite+pysqlite:///{tmp_path / 'frontend-pages-test.db'}",
        "frontend_base_url": DEV_URL,
    }
    values.update(overrides)
    return Settings(_env_file=None, **values)  # type: ignore[arg-type]


def _client(tmp_path: Path, **overrides: object) -> TestClient:
    return TestClient(create_app(_settings(tmp_path, **overrides)))


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    with _client(tmp_path) as test_client:
        yield test_client


def test_login_redirects_to_frontend_dev_server(client: TestClient) -> None:
    response = client.get("/login", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == f"{DEV_URL}/login"
    assert 'id="login-form"' not in response.text
    assert "/api/v1/auth/me" not in response.text


def test_register_redirects_to_frontend_dev_server(client: TestClient) -> None:
    response = client.get("/register", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == f"{DEV_URL}/register"


def test_redirect_uses_configured_frontend_url(tmp_path: Path) -> None:
    with _client(tmp_path, frontend_base_url="http://demo.example.test:4180") as client:
        response = client.get("/login", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "http://demo.example.test:4180/login"


def test_production_serves_built_spa_for_both_routes(tmp_path: Path) -> None:
    dist = tmp_path / "dist"
    dist.mkdir()
    index = '<!doctype html><html lang="fa" dir="rtl"><body><div id="app"></div></body></html>'
    (dist / "index.html").write_text(index, encoding="utf-8")

    with _client(tmp_path, environment="production", frontend_dist_dir=str(dist)) as client:
        login = client.get("/login")
        register = client.get("/register")

    assert login.status_code == 200
    assert "text/html" in login.headers["content-type"]
    assert '<div id="app"></div>' in login.text
    assert register.status_code == 200
    assert register.text == login.text


def test_production_without_build_returns_error_envelope(tmp_path: Path) -> None:
    with _client(
        tmp_path,
        environment="production",
        frontend_dist_dir=str(tmp_path / "missing-dist"),
    ) as client:
        response = client.get("/login")

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "service_unavailable"
