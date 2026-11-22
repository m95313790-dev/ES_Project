"""F-002 Red: refresh rotation, idle/absolute expiry, and reuse detection."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

NOW = datetime(2026, 1, 1, tzinfo=UTC)


def test_refresh_is_valid_within_14_day_idle_window() -> None:
    from app.domain.identity.sessions import is_refresh_usable

    assert is_refresh_usable(
        issued_at=NOW - timedelta(days=13),
        last_used_at=NOW - timedelta(days=13),
        absolute_expires_at=NOW + timedelta(days=17),
        now=NOW,
    )


def test_refresh_expires_after_14_day_idle_window() -> None:
    from app.domain.identity.sessions import is_refresh_usable

    assert not is_refresh_usable(
        issued_at=NOW - timedelta(days=20),
        last_used_at=NOW - timedelta(days=15),
        absolute_expires_at=NOW + timedelta(days=10),
        now=NOW,
    )


def test_absolute_30_day_cap_wins_over_recent_activity() -> None:
    from app.domain.identity.sessions import is_refresh_usable

    assert not is_refresh_usable(
        issued_at=NOW - timedelta(days=31),
        last_used_at=NOW - timedelta(minutes=1),
        absolute_expires_at=NOW - timedelta(days=1),
        now=NOW,
    )


def test_replay_inside_60_second_grace_is_idempotent() -> None:
    from app.domain.identity.sessions import evaluate_refresh_replay

    decision = evaluate_refresh_replay(
        consumed_at=NOW - timedelta(seconds=30),
        now=NOW,
    )
    assert decision.revoke_family is False
    assert decision.allow_same_session is True


def test_replay_after_60_second_grace_revokes_family() -> None:
    from app.domain.identity.sessions import evaluate_refresh_replay

    decision = evaluate_refresh_replay(
        consumed_at=NOW - timedelta(seconds=61),
        now=NOW,
    )
    assert decision.revoke_family is True
    assert decision.allow_same_session is False
