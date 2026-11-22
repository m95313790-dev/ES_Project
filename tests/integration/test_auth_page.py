"""F-016: static authentication demo page served by FastAPI."""

from __future__ import annotations

from pathlib import Path

import pytest
from app.core.config import Settings
from app.main import create_app
from fastapi import FastAPI
from fastapi.testclient import TestClient


def _test_app(tmp_path: Path) -> FastAPI:
    settings = Settings(
        _env_file=None,
        environment="test",
        database_url=f"sqlite+pysqlite:///{tmp_path / 'auth-page-test.db'}",
    )
    return create_app(settings)


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    with TestClient(_test_app(tmp_path)) as test_client:
        yield test_client


def test_login_returns_auth_page_html(client: TestClient) -> None:
    response = client.get("/login")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    html = response.text
    assert "/api/v1/auth/register" in html
    assert "/api/v1/auth/login" in html
    assert "/api/v1/auth/me" in html
    assert 'id="login-form"' in html
    assert 'id="register-form"' in html


def test_register_returns_same_html_as_login(client: TestClient) -> None:
    login_html = client.get("/login").text
    response = client.get("/register")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert response.text == login_html


def test_static_mount_serves_auth_html(client: TestClient) -> None:
    response = client.get("/static/auth.html")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert 'id="login-form"' in response.text


def test_auth_html_is_self_contained(client: TestClient) -> None:
    html = client.get("/login").text

    assert "<style>" in html
    assert "<script>" in html
    assert "vue" not in html.lower()
    assert "node_modules" not in html.lower()
    assert "<script src" not in html.lower()
    assert "<link" not in html.lower()


def test_auth_html_has_interactive_states(client: TestClient) -> None:
    html = client.get("/login").text.lower()

    assert "role=tab" in html or 'role="tab"' in html
    assert "dataset.action" in html or "data-action" in html
    assert "loading" in html
    assert 'id="success-message"' in html
    assert 'id="error-message"' in html
    assert 'id="dashboard"' in html
    assert "email" in html
    assert "role" in html


def test_auth_html_is_under_400_lines(client: TestClient) -> None:
    response = client.get("/login")

    assert response.status_code == 200
    html = response.text
    assert "<html" in html.lower()
    assert len(html.splitlines()) < 400
