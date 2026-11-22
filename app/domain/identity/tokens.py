"""Single-purpose, expiring token rules (pure)."""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta
from enum import StrEnum

VERIFICATION_TOKEN_TTL = timedelta(hours=24)
RESET_TOKEN_TTL = timedelta(minutes=30)


class TokenPurpose(StrEnum):
    """The only purposes for which identity tokens may be issued."""

    VERIFY_EMAIL = "verify_email"
    RESET_PASSWORD = "reset_password"


TOKEN_TTLS: dict[TokenPurpose, timedelta] = {
    TokenPurpose.VERIFY_EMAIL: VERIFICATION_TOKEN_TTL,
    TokenPurpose.RESET_PASSWORD: RESET_TOKEN_TTL,
}


def hash_token(token: str) -> str:
    """Return the SHA-256 hex digest stored in place of a raw token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def token_expiry(purpose: TokenPurpose, created_at: datetime) -> datetime:
    """Compute the UTC expiry instant for a token purpose."""
    return created_at + TOKEN_TTLS[purpose]


def is_token_usable(
    *,
    actual_purpose: TokenPurpose,
    expected_purpose: TokenPurpose,
    created_at: datetime,
    now: datetime,
    consumed_at: datetime | None = None,
) -> bool:
    """Return True only for an unused, unexpired token of the expected purpose."""
    if actual_purpose != expected_purpose or consumed_at is not None:
        return False
    if now < created_at:
        return False
    return now < token_expiry(expected_purpose, created_at)
