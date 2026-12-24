"""F-002 Red: registration API behavior."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.repositories.identity.models import EmailOutboxModel
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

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


class _FailingSender:
    """SMTP-replacement that always fails, like an unreachable dev mail server."""

    def __init__(self) -> None:
        self.calls = 0

    def send(self, *, recipient: str, template: str, payload: dict[str, object]) -> None:
        self.calls += 1
        raise ConnectionError("smtp unavailable")


def test_exhausted_and_backed_off_outbox_messages_are_not_retried(
    client: TestClient, app: FastAPI
) -> None:
    """A dead SMTP server must not make every later request slower (seen on 2026-11-27)."""
    assert _register(client, "stale@example.com").status_code == 201

    session_factory = app.state.session_factory
    with session_factory() as session:
        row = session.scalar(
            select(EmailOutboxModel).where(EmailOutboxModel.recipient == "stale@example.com")
        )
        assert row is not None
        row.attempts = 3  # outbox_max_attempts default
        row.next_attempt_at = None
        session.commit()

    failing = _FailingSender()
    app.state.email_sender = failing
    assert _register(client, "fresh@example.com").status_code == 201

    # Only the new message is attempted; the exhausted one is left for review.
    assert failing.calls == 1
    with session_factory() as session:
        fresh = session.scalar(
            select(EmailOutboxModel).where(EmailOutboxModel.recipient == "fresh@example.com")
        )
        assert fresh is not None
        assert fresh.attempts == 1
        assert fresh.next_attempt_at is not None
        due_at = fresh.next_attempt_at.replace(tzinfo=UTC)  # SQLite stores naive UTC
        assert due_at > datetime.now(UTC) + timedelta(seconds=30)

    # A retry attempt before the backoff window ends is skipped, so the next request stays fast.
    assert _register(client, "later@example.com").status_code == 201
    assert failing.calls == 2


def test_registration_rejects_password_violating_policy(client: TestClient) -> None:
    response = client.post(
        REGISTER_URL,
        json={"email": "weak@example.com", "password": "short1"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
