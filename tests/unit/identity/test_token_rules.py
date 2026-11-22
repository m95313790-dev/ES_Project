"""F-002 Red: single-purpose, expiring verification and reset tokens."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

NOW = datetime(2026, 1, 1, tzinfo=UTC)


def _usable(actual_purpose: object, expected_purpose: object, **kwargs: object) -> bool:
    from app.domain.identity.tokens import is_token_usable

    return is_token_usable(
        actual_purpose=actual_purpose,  # type: ignore[arg-type]
        expected_purpose=expected_purpose,  # type: ignore[arg-type]
        now=NOW,
        **kwargs,  # type: ignore[arg-type]
    )


def test_verification_token_is_usable_before_24_hours() -> None:
    from app.domain.identity.tokens import TokenPurpose

    assert _usable(
        TokenPurpose.VERIFY_EMAIL,
        TokenPurpose.VERIFY_EMAIL,
        created_at=NOW - timedelta(hours=23, minutes=59),
    )


def test_verification_token_expires_after_24_hours() -> None:
    from app.domain.identity.tokens import TokenPurpose

    assert not _usable(
        TokenPurpose.VERIFY_EMAIL,
        TokenPurpose.VERIFY_EMAIL,
        created_at=NOW - timedelta(hours=24, minutes=1),
    )


def test_reset_token_is_usable_before_30_minutes() -> None:
    from app.domain.identity.tokens import TokenPurpose

    assert _usable(
        TokenPurpose.RESET_PASSWORD,
        TokenPurpose.RESET_PASSWORD,
        created_at=NOW - timedelta(minutes=29),
    )


def test_reset_token_expires_after_30_minutes() -> None:
    from app.domain.identity.tokens import TokenPurpose

    assert not _usable(
        TokenPurpose.RESET_PASSWORD,
        TokenPurpose.RESET_PASSWORD,
        created_at=NOW - timedelta(minutes=31),
    )


def test_consumed_token_is_not_usable() -> None:
    from app.domain.identity.tokens import TokenPurpose

    assert not _usable(
        TokenPurpose.RESET_PASSWORD,
        TokenPurpose.RESET_PASSWORD,
        created_at=NOW - timedelta(minutes=1),
        consumed_at=NOW - timedelta(seconds=1),
    )


def test_token_of_wrong_purpose_is_not_usable() -> None:
    from app.domain.identity.tokens import TokenPurpose

    assert not _usable(
        TokenPurpose.RESET_PASSWORD,
        TokenPurpose.VERIFY_EMAIL,
        created_at=NOW - timedelta(minutes=1),
    )


def test_token_hash_is_sha256_hex() -> None:
    from app.domain.identity.tokens import hash_token

    token_hash = hash_token("a-256-bit-random-token")
    assert len(token_hash) == 64
    assert all(character in "0123456789abcdef" for character in token_hash)
    assert hash_token("a-256-bit-random-token") == token_hash
    assert hash_token("another-token") != token_hash
