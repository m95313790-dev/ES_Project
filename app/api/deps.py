"""Shared FastAPI dependencies."""

from __future__ import annotations

import secrets
from collections.abc import Iterator
from typing import TYPE_CHECKING

from fastapi import Request
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.errors import ApiError
from app.services.identity.support import RequestContext, hash_value
from app.services.identity.tokens import Principal, decode_access_token, new_identifier

if TYPE_CHECKING:
    from app.services.identity.service import IdentityService


def get_db_session(request: Request) -> Iterator[Session]:
    """Yield a request-scoped session and always close it afterwards."""
    session_factory: sessionmaker[Session] = request.app.state.session_factory
    with session_factory() as session:
        yield session


def get_settings_from_app(request: Request) -> Settings:
    """Return the settings bound to this app instance (not the process-wide cache)."""
    settings: Settings = request.app.state.settings
    return settings


def get_identity_service(request: Request) -> IdentityService:
    """Build an identity service that resolves the email adapter lazily per request.

    Tests replace ``app.state.email_sender`` after app creation, so the adapter must never be
    captured at service construction time.
    """
    from app.services.identity.service import IdentityService

    settings = get_settings_from_app(request)
    return IdentityService(settings, lambda: getattr(request.app.state, "email_sender", None))


def request_context(request: Request) -> RequestContext:
    """Extract non-sensitive request metadata for audit records."""
    return RequestContext(
        ip_hash=hash_value(request.client.host if request.client else None),
        user_agent_hash=hash_value(request.headers.get("user-agent")),
        correlation_id=request.headers.get("x-correlation-id") or new_identifier(),
    )


def require_csrf(request: Request, settings: Settings) -> None:
    """Enforce double-submit CSRF for cookie-authenticated state-changing requests."""
    cookie_token = request.cookies.get(settings.csrf_cookie_name)
    header_token = request.headers.get(settings.csrf_header_name)
    if (
        not cookie_token
        or not header_token
        or not secrets.compare_digest(cookie_token, header_token)
    ):
        raise ApiError(403, "csrf_failed", "CSRF token is missing or does not match.")


def uses_bearer(request: Request) -> bool:
    """Report whether the request authenticated with a bearer token."""
    return request.headers.get("authorization", "").lower().startswith("bearer ")


def get_current_principal(request: Request) -> Principal:
    """Authenticate an access token from the bearer header or the access cookie."""
    settings = get_settings_from_app(request)
    authorization = request.headers.get("authorization", "")
    bearer = authorization[7:] if authorization.lower().startswith("bearer ") else None
    token = bearer or request.cookies.get(settings.access_cookie_name)
    if not token:
        raise ApiError(401, "unauthorized", "Authentication is required.")

    principal = decode_access_token(token=token, settings=settings)

    if bearer is None and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        require_csrf(request, settings)
    return principal
