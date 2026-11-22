"""Rate-limit thresholds and window rules (pure)."""

from __future__ import annotations

from datetime import datetime, timedelta
from enum import StrEnum

LOGIN_WINDOW = timedelta(minutes=15)
HOURLY_WINDOW = timedelta(hours=1)


class LimitKey(StrEnum):
    """Rate-limited operations defined in SPEC R12."""

    LOGIN = "login"
    FORGOT_PASSWORD = "forgot_password"
    RESEND_VERIFICATION = "resend_verification"
    REFRESH = "refresh"


LIMITS: dict[LimitKey, tuple[int, timedelta]] = {
    LimitKey.LOGIN: (5, LOGIN_WINDOW),
    LimitKey.FORGOT_PASSWORD: (3, HOURLY_WINDOW),
    LimitKey.RESEND_VERIFICATION: (2, HOURLY_WINDOW),
    LimitKey.REFRESH: (60, HOURLY_WINDOW),
}


def is_rate_limit_exceeded(
    *,
    key: LimitKey,
    count: int,
    window_start: datetime,
    now: datetime,
) -> bool:
    """Return True when the count reached the threshold within the active window."""
    threshold, window = LIMITS[key]
    return count >= threshold and now - window_start < window


def window_has_expired(*, window_start: datetime, now: datetime, key: LimitKey) -> bool:
    """Return True when a rate-limit window must be reset."""
    _, window = LIMITS[key]
    return now - window_start >= window
