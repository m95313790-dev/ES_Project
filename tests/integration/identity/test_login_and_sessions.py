"""F-002 Red: login, 1-hour access tokens, refresh, logout, CSRF, rate limits."""

from __future__ import annotations

import base64
import json

from fastapi.testclient import TestClient

EMAIL = "member@example.com"
PASSWORD = "Abcdefghijk1"


def _register_and_login(client: TestClient) -> dict[str, object]:
    assert (
        client.post(
            "/api/v1/auth/register", json={"email": EMAIL, "password": PASSWORD}
        ).status_code
        == 201
    )
    response = client.post("/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert response.status_code == 200
    return dict(response.json())


def _jwt_payload(token: str) -> dict[str, object]:
    payload = token.split(".")[1]
    return dict(json.loads(base64.urlsafe_b64decode(payload + "==")))  # type: ignore[arg-type]


def test_login_returns_one_hour_access_token(client: TestClient) -> None:
    tokens = _register_and_login(client)

    claims = _jwt_payload(str(tokens["access_token"]))
    assert claims["exp"] - claims["iat"] == 3600
    assert claims["sub"]
    assert claims["role"] == "Member"
    assert "jti" in claims


def test_unverified_user_can_login_and_me_reports_false(client: TestClient) -> None:
    _register_and_login(client)

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["email_verified"] is False


def test_login_failure_returns_invalid_credentials(client: TestClient) -> None:
    _register_and_login(client)

    response = client.post(
        "/api/v1/auth/login", json={"email": EMAIL, "password": "WrongPassword1"}
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_credentials"


def test_refresh_rotates_refresh_token(client: TestClient) -> None:
    tokens = _register_and_login(client)
    old_refresh = str(tokens["refresh_token"])

    response = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})

    assert response.status_code == 200
    new_tokens = response.json()
    assert new_tokens["refresh_token"] != old_refresh
    assert new_tokens["access_token"] != tokens["access_token"]


def test_logout_revokes_refresh_token(client: TestClient) -> None:
    tokens = _register_and_login(client)
    refresh_token = str(tokens["refresh_token"])

    # Logout is a state-changing cookie-authenticated request, so it must carry CSRF (ADR-0002).
    csrf_token = client.cookies.get("dl_csrf")
    assert csrf_token is not None
    logout = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf_token})
    assert logout.status_code == 204

    # Refresh is exempt from CSRF because the token is supplied in the JSON body.
    refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh.status_code == 401


def test_csrf_header_is_required_for_cookie_authenticated_post(client: TestClient) -> None:
    _register_and_login(client)

    response = client.post("/api/v1/auth/logout")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"


def test_login_rate_limit_returns_429(client: TestClient) -> None:
    assert (
        client.post(
            "/api/v1/auth/register", json={"email": EMAIL, "password": PASSWORD}
        ).status_code
        == 201
    )

    for _ in range(5):
        failed = client.post(
            "/api/v1/auth/login", json={"email": EMAIL, "password": "WrongPassword1"}
        )
        assert failed.status_code == 401

    limited = client.post("/api/v1/auth/login", json={"email": EMAIL, "password": "WrongPassword1"})
    assert limited.status_code == 429
    assert limited.json()["error"]["code"] == "rate_limited"
