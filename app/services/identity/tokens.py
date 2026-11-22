"""Access-token issuance/validation and opaque secret generation (F-002 / ADR-0002)."""

from __future__ import annotations

import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta

import jwt

from app.core.config import Settings
from app.core.errors import ApiError

ACCESS_TOKEN_LEEWAY_SECONDS = 60


@dataclass(frozen=True, slots=True)
class Principal:
    """The authenticated identity extracted from a validated access token."""

    user_id: str
    role: str
    email_verified: bool
    jti: str
    family_id: str | None


@dataclass(frozen=True, slots=True)
class TokenPair:
    """A freshly issued access/refresh token pair."""

    access_token: str
    refresh_token: str


def new_identifier() -> str:
    """Return a random UUID4 string for ids and JWT ids."""
    return str(uuid.uuid4())


def new_opaque_token() -> str:
    """Generate an opaque 256-bit token (43 URL-safe characters)."""
    return secrets.token_urlsafe(32)


def refresh_expiries(now: datetime, settings: Settings) -> tuple[datetime, datetime]:
    """Compute the idle and absolute expiry instants for a new refresh token."""
    return (
        now + timedelta(days=settings.refresh_idle_days),
        now + timedelta(days=settings.refresh_absolute_days),
    )


def issue_access_token(
    *,
    user_id: str,
    role: str,
    email_verified: bool,
    family_id: str,
    settings: Settings,
    now: datetime,
) -> str:
    """Issue a short-lived signed JWT carrying the F-002 identity claims."""
    issued_at = int(now.timestamp())
    claims: dict[str, object] = {
        "sub": user_id,
        "jti": new_identifier(),
        "role": role,
        "email_verified": email_verified,
        "fam": family_id,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": issued_at,
        "exp": issued_at + settings.access_token_minutes * 60,
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(*, token: str, settings: Settings) -> Principal:
    """Validate signature, issuer, audience, and expiry; return the principal."""
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            leeway=ACCESS_TOKEN_LEEWAY_SECONDS,
            options={"require": ["exp", "iat", "sub", "jti"]},
        )
    except jwt.PyJWTError as exc:
        raise ApiError(401, "unauthorized", "Authentication token is invalid or expired.") from exc

    return Principal(
        user_id=str(claims["sub"]),
        role=str(claims.get("role", "Member")),
        email_verified=bool(claims.get("email_verified", False)),
        jti=str(claims["jti"]),
        family_id=str(claims["fam"]) if claims.get("fam") else None,
    )
