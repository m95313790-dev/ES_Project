"""F-002 Red: verification and password-recovery flows."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

EMAIL = "member@example.com"
PASSWORD = "Abcdefghijk1"


def _register(client: TestClient) -> None:
    assert (
        client.post(
            "/api/v1/auth/register", json={"email": EMAIL, "password": PASSWORD}
        ).status_code
        == 201
    )


def _token_from_sender(app: FastAPI, template: str) -> str:
    """Read the real single-use token recorded by the fake email sender for a template."""
    sender = app.state.email_sender
    matching = [message for message in sender.messages if message["template"] == template]
    assert matching, f"No {template!r} email was dispatched"
    token = matching[-1]["payload"]["token"]
    assert isinstance(token, str) and token, f"{template!r} payload has no raw token"
    return token


def test_forgot_password_response_is_identical_for_known_and_unknown_email(
    client: TestClient,
) -> None:
    _register(client)

    known = client.post("/api/v1/auth/password/forgot", json={"email": EMAIL})
    unknown = client.post("/api/v1/auth/password/forgot", json={"email": "nobody@example.com"})

    assert known.status_code == 202
    assert unknown.status_code == 202
    assert known.json() == unknown.json()


def test_reset_token_is_single_use(client: TestClient, app: FastAPI) -> None:
    _register(client)
    assert client.post("/api/v1/auth/password/forgot", json={"email": EMAIL}).status_code == 202
    token = _token_from_sender(app, "reset_password")

    first = client.post(
        "/api/v1/auth/password/reset", json={"token": token, "new_password": "NewPassword123"}
    )
    replay = client.post(
        "/api/v1/auth/password/reset", json={"token": token, "new_password": "AnotherPass123"}
    )

    assert first.status_code == 204
    assert replay.status_code == 400
    assert replay.json()["error"]["code"] == "invalid_token"


def test_password_reset_revokes_all_session_families(client: TestClient, app: FastAPI) -> None:
    _register(client)
    login = client.post("/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert login.status_code == 200
    refresh_token = str(login.json()["refresh_token"])
    assert client.post("/api/v1/auth/password/forgot", json={"email": EMAIL}).status_code == 202
    token = _token_from_sender(app, "reset_password")

    reset = client.post(
        "/api/v1/auth/password/reset",
        json={"token": token, "new_password": "NewPassword123"},
    )
    assert reset.status_code == 204

    refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh.status_code == 401


def test_verification_token_is_single_use(client: TestClient, app: FastAPI) -> None:
    _register(client)
    token = _token_from_sender(app, "verify_email")

    first = client.post("/api/v1/auth/verify-email", json={"token": token})
    replay = client.post("/api/v1/auth/verify-email", json={"token": token})

    assert first.status_code == 204
    assert replay.status_code == 400
    assert replay.json()["error"]["code"] == "invalid_token"


def test_wrong_purpose_or_expired_token_returns_invalid_token(client: TestClient) -> None:
    _register(client)

    response = client.post(
        "/api/v1/auth/password/reset",
        json={"token": "wrong-purpose-or-expired", "new_password": "NewPassword123"},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_token"
