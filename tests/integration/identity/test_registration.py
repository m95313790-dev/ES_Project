"""F-002 Red: registration API behavior."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

REGISTER_URL = "/api/v1/auth/register"
VALID_PASSWORD = "Abcdefghijk1"


def _register(client: TestClient, email: str = "member@example.com") -> object:
    return client.post(REGISTER_URL, json={"email": email, "password": VALID_PASSWORD})


def test_register_creates_member_and_queues_verification_email(
    client: TestClient, app: FastAPI
) -> None:
    response = _register(client)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "member@example.com"
    assert body["role"] == "Member"
    assert body["email_verified"] is False
    sender: object = app.state.email_sender
    assert len(sender.messages) == 1  # type: ignore[attr-defined]


def test_duplicate_email_with_different_casing_returns_409(client: TestClient) -> None:
    assert _register(client, "User@Example.com").status_code == 201

    duplicate = _register(client, "user@example.com")

    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "email_already_registered"


def test_registration_rejects_role_selection(client: TestClient) -> None:
    response = client.post(
        REGISTER_URL,
        json={"email": "staff@example.com", "password": VALID_PASSWORD, "role": "Admin"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_registration_rejects_password_violating_policy(client: TestClient) -> None:
    response = client.post(
        REGISTER_URL,
        json={"email": "weak@example.com", "password": "short1"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
