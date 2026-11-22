"""Refresh-session lifetime and rotation rules (pure)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

REFRESH_IDLE_TTL = timedelta(days=14)
REFRESH_ABSOLUTE_TTL = timedelta(days=30)
REFRESH_REUSE_GRACE = timedelta(seconds=60)


@dataclass(frozen=True, slots=True)
class ReplayDecision:
    """Outcome of presenting an already-consumed refresh token."""

    revoke_family: bool
    allow_same_session: bool


def is_refresh_usable(
    *,
    issued_at: datetime,
    last_used_at: datetime,
    absolute_expires_at: datetime,
    now: datetime,
) -> bool:
    """Check idle expiry and the absolute session cap."""
    if now < issued_at or now >= absolute_expires_at:
        return False
    return now <= last_used_at + REFRESH_IDLE_TTL


def evaluate_refresh_replay(*, consumed_at: datetime | None, now: datetime) -> ReplayDecision:
    """Allow a short idempotency grace window; revoke the family after it."""
    if consumed_at is None:
        return ReplayDecision(revoke_family=False, allow_same_session=True)
    if now - consumed_at <= REFRESH_REUSE_GRACE:
        return ReplayDecision(revoke_family=False, allow_same_session=True)
    return ReplayDecision(revoke_family=True, allow_same_session=False)
