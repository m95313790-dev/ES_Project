"""F-002 Red: rate-limit thresholds from SPEC R12."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

NOW = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.mark.parametrize(
    ("limit", "count", "window", "expected"),
    [
        ("login", 4, timedelta(minutes=14), False),
        ("login", 5, timedelta(minutes=14), True),
        ("login", 5, timedelta(minutes=16), False),
        ("forgot_password", 3, timedelta(minutes=59), True),
        ("resend_verification", 2, timedelta(minutes=59), True),
        ("refresh", 60, timedelta(minutes=59), True),
    ],
)
def test_rate_limit_thresholds(limit: str, count: int, window: timedelta, expected: bool) -> None:
    from app.domain.identity.rate_limit import LimitKey, is_rate_limit_exceeded

    assert (
        is_rate_limit_exceeded(
            key=LimitKey(limit),
            count=count,
            window_start=NOW - window,
            now=NOW,
        )
        is expected
    )
