"""F-002 Red: secrets, cookies, and cache headers."""

from __future__ import annotations

import logging

import pytest
from fastapi.testclient import TestClient

EMAIL = "member@example.com"
PASSWORD = "Abcdefghijk1"


def test_password_is_absent_from_responses_and_logs(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.DEBUG):
        response = client.post("/api/v1/auth/register", json={"email": EMAIL, "password": PASSWORD})

    assert response.status_code == 201
    assert PASSWORD not in response.text
    assert PASSWORD not in caplog.text


def test_auth_cookies_are_httponly_and_samesite_lax(client: TestClient) -> None:
    assert (
        client.post(
            "/api/v1/auth/register", json={"email": EMAIL, "password": PASSWORD}
        ).status_code
        == 201
    )
    response = client.post("/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD})

    assert response.status_code == 200
    cookies = response.headers.get_list("set-cookie")
    access_cookie = next(cookie for cookie in cookies if cookie.startswith("dl_access="))
    refresh_cookie = next(cookie for cookie in cookies if cookie.startswith("dl_refresh="))
    for cookie in (access_cookie, refresh_cookie):
        lowered = cookie.lower()
        assert "httponly" in lowered
        assert "samesite=lax" in lowered


def test_auth_responses_are_not_cacheable(client: TestClient) -> None:
    assert (
        client.post(
            "/api/v1/auth/register", json={"email": EMAIL, "password": PASSWORD}
        ).status_code
        == 201
    )

    response = client.post("/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD})

    assert response.status_code == 200
    assert "no-store" in response.headers["cache-control"].lower()
