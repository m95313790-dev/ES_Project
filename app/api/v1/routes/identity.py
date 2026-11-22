"""Identity HTTP routes: transport concerns only, no business rules (F-002)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Body, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import (
    get_current_principal,
    get_db_session,
    get_identity_service,
    get_settings_from_app,
    request_context,
    require_csrf,
    uses_bearer,
)
from app.api.v1.schemas.identity import (
    AcceptedResponse,
    EmailRequest,
    LoginRequest,
    MeResponse,
    RefreshRequest,
    RegisterRequest,
    RegisterResponse,
    ResetPasswordRequest,
    TokenRequest,
    TokenResponse,
)
from app.core.config import Settings
from app.services.identity.service import IdentityService
from app.services.identity.tokens import Principal, TokenPair, new_opaque_token

router = APIRouter(prefix="/auth", tags=["identity"])

_GENERIC_ACCEPTED = "If the account exists, instructions have been sent."

DbSession = Annotated[Session, Depends(get_db_session)]
IdentityServiceDep = Annotated[IdentityService, Depends(get_identity_service)]
CurrentPrincipal = Annotated[Principal, Depends(get_current_principal)]
OptionalRefreshBody = Annotated[RefreshRequest | None, Body()]


def _now() -> datetime:
    return datetime.now(UTC)


def _no_store(response: Response) -> None:
    response.headers["Cache-Control"] = "no-store"
    response.headers["Vary"] = "Cookie"


def _set_auth_cookies(
    response: Response, settings: Settings, tokens: TokenPair, csrf_token: str
) -> None:
    secure = settings.environment == "production"
    response.set_cookie(
        settings.access_cookie_name,
        tokens.access_token,
        max_age=settings.access_token_minutes * 60,
        httponly=True,
        samesite="lax",
        secure=secure,
        path="/",
    )
    response.set_cookie(
        settings.refresh_cookie_name,
        tokens.refresh_token,
        max_age=settings.refresh_idle_days * 24 * 60 * 60,
        httponly=True,
        samesite="lax",
        secure=secure,
        path=f"{settings.api_v1_prefix}/auth",
    )
    response.set_cookie(
        settings.csrf_cookie_name,
        csrf_token,
        max_age=settings.refresh_idle_days * 24 * 60 * 60,
        httponly=False,
        samesite="lax",
        secure=secure,
        path="/",
    )


def _clear_auth_cookies(response: Response, settings: Settings) -> None:
    response.delete_cookie(settings.access_cookie_name, path="/")
    response.delete_cookie(settings.refresh_cookie_name, path=f"{settings.api_v1_prefix}/auth")
    response.delete_cookie(settings.csrf_cookie_name, path="/")


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a Member account",
    operation_id="auth_register",
)
def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    session: DbSession,
    service: IdentityServiceDep,
) -> RegisterResponse:
    result = service.register(
        session,
        email=payload.email,
        password=payload.password,
        context=request_context(request),
        now=_now(),
    )
    _no_store(response)
    return RegisterResponse(
        id=result.id,
        email=result.email,
        role=result.role,
        email_verified=result.email_verified,
    )


@router.post(
    "/verify-email",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Consume an email verification token",
    operation_id="auth_verify_email",
)
def verify_email(
    payload: TokenRequest,
    request: Request,
    session: DbSession,
    service: IdentityServiceDep,
) -> Response:
    service.verify_email(session, token=payload.token, context=request_context(request), now=_now())
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    _no_store(response)
    return response


@router.post(
    "/resend-verification",
    response_model=AcceptedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Resend the verification email",
    operation_id="auth_resend_verification",
)
def resend_verification(
    payload: EmailRequest,
    request: Request,
    response: Response,
    session: DbSession,
    service: IdentityServiceDep,
) -> AcceptedResponse:
    service.resend_verification(
        session, email=payload.email, context=request_context(request), now=_now()
    )
    _no_store(response)
    return AcceptedResponse(message=_GENERIC_ACCEPTED)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and issue tokens",
    operation_id="auth_login",
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    session: DbSession,
    service: IdentityServiceDep,
) -> TokenResponse:
    settings = get_settings_from_app(request)
    tokens = service.login(
        session,
        email=payload.email,
        password=payload.password,
        context=request_context(request),
        now=_now(),
    )
    _set_auth_cookies(response, settings, tokens, new_opaque_token())
    _no_store(response)
    return TokenResponse(
        access_token=tokens.access_token,
        refresh_token=tokens.refresh_token,
        expires_in=settings.access_token_minutes * 60,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Rotate an access/refresh token pair",
    operation_id="auth_refresh",
)
def refresh(
    request: Request,
    response: Response,
    session: DbSession,
    service: IdentityServiceDep,
    payload: OptionalRefreshBody = None,
) -> TokenResponse:
    settings = get_settings_from_app(request)
    raw = payload.refresh_token if payload else None
    if not raw:
        raw = request.cookies.get(settings.refresh_cookie_name)
        if raw and not uses_bearer(request):
            require_csrf(request, settings)

    tokens = service.refresh(
        session, refresh_token=raw, context=request_context(request), now=_now()
    )
    _set_auth_cookies(response, settings, tokens, new_opaque_token())
    _no_store(response)
    return TokenResponse(
        access_token=tokens.access_token,
        refresh_token=tokens.refresh_token,
        expires_in=settings.access_token_minutes * 60,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Revoke the current session family",
    operation_id="auth_logout",
)
def logout(
    request: Request,
    principal: CurrentPrincipal,
    session: DbSession,
    service: IdentityServiceDep,
) -> Response:
    settings = get_settings_from_app(request)
    raw = request.cookies.get(settings.refresh_cookie_name)
    service.logout(
        session,
        principal=principal,
        refresh_token=raw,
        context=request_context(request),
        now=_now(),
    )
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    _no_store(response)
    _clear_auth_cookies(response, settings)
    return response


@router.get(
    "/me",
    response_model=MeResponse,
    summary="Return the authenticated account's public fields",
    operation_id="auth_me",
)
def me(
    request: Request,
    response: Response,
    principal: CurrentPrincipal,
    session: DbSession,
    service: IdentityServiceDep,
) -> MeResponse:
    view = service.me(session, principal=principal)
    _no_store(response)
    return MeResponse(
        id=view.id,
        email=view.email,
        role=view.role,
        email_verified=view.email_verified,
        status=view.status,
    )


@router.post(
    "/password/forgot",
    response_model=AcceptedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Request a password reset email",
    operation_id="auth_password_forgot",
)
def forgot_password(
    payload: EmailRequest,
    request: Request,
    response: Response,
    session: DbSession,
    service: IdentityServiceDep,
) -> AcceptedResponse:
    service.forgot_password(
        session, email=payload.email, context=request_context(request), now=_now()
    )
    _no_store(response)
    return AcceptedResponse(message=_GENERIC_ACCEPTED)


@router.post(
    "/password/reset",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Consume a reset token and set a new password",
    operation_id="auth_password_reset",
)
def reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    session: DbSession,
    service: IdentityServiceDep,
) -> Response:
    service.reset_password(
        session,
        token=payload.token,
        new_password=payload.new_password,
        context=request_context(request),
        now=_now(),
    )
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    _no_store(response)
    return response
