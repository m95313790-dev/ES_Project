"""Identity application services: registration, sessions, recovery, and audit (F-002)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from typing import NoReturn

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import ApiError
from app.domain.identity.email import InvalidEmailError, normalize_email
from app.domain.identity.password import (
    InvalidPasswordError,
    hash_password,
    needs_rehash,
    validate_password,
    verify_password,
)
from app.domain.identity.ports import EmailSender
from app.domain.identity.rate_limit import LimitKey
from app.domain.identity.sessions import evaluate_refresh_replay, is_refresh_usable
from app.domain.identity.tokens import (
    TokenPurpose,
    hash_token,
    is_token_usable,
    token_expiry,
)
from app.repositories.identity.models import SessionModel, TokenModel, UserModel

from .support import (
    RequestContext,
    as_utc,
    check_rate_limit,
    dispatch_pending_emails,
    hash_value,
    queue_email,
    record_event,
    record_rate_limit_event,
)
from .tokens import (
    Principal,
    TokenPair,
    issue_access_token,
    new_identifier,
    new_opaque_token,
    refresh_expiries,
)

SenderProvider = Callable[[], "EmailSender | None"]


@dataclass(frozen=True, slots=True)
class RegisteredUser:
    id: str
    email: str
    role: str
    email_verified: bool


@dataclass(frozen=True, slots=True)
class UserView:
    id: str
    email: str
    role: str
    email_verified: bool
    status: str


@lru_cache(maxsize=1)
def _dummy_password_hash() -> str:
    """A real Argon2 hash used to equalize timing for unknown-email logins."""
    return hash_password("TimingEqualization1")


class IdentityService:
    """Application use cases for identity. No FastAPI or HTTP dependencies."""

    def __init__(self, settings: Settings, sender_provider: SenderProvider) -> None:
        self._settings = settings
        self._sender_provider = sender_provider

    # --- validation helpers -------------------------------------------------

    @staticmethod
    def _validated_email(raw: str) -> str:
        try:
            return normalize_email(raw)
        except InvalidEmailError as exc:
            raise ApiError(
                422,
                "validation_error",
                "The request failed validation.",
                details=[{"loc": ["body", "email"], "msg": str(exc), "type": "value_error"}],
            ) from exc

    @staticmethod
    def _validated_password(raw: str, *, field: str = "password") -> None:
        try:
            validate_password(raw)
        except InvalidPasswordError as exc:
            raise ApiError(
                422,
                "validation_error",
                "The request failed validation.",
                details=[{"loc": ["body", field], "msg": str(exc), "type": "value_error"}],
            ) from exc

    @staticmethod
    def _best_effort_email(raw: str) -> str:
        """Normalize for lookups without disclosing validation failures to attackers."""
        try:
            return normalize_email(raw)
        except InvalidEmailError:
            return raw.strip().lower()

    # --- token / email helpers ----------------------------------------------

    def _dispatch(self, session: Session, now: datetime) -> None:
        sender = self._sender_provider()
        if sender is None:
            # Leave the committed outbox row for a later worker (R9: never roll back the change).
            return
        dispatch_pending_emails(session, sender=sender, settings=self._settings, now=now)

    def _issue_verification_token(
        self, session: Session, *, user_id: str, recipient: str, now: datetime
    ) -> None:
        raw = new_opaque_token()
        session.add(
            TokenModel(
                id=new_identifier(),
                user_id=user_id,
                purpose=TokenPurpose.VERIFY_EMAIL.value,
                token_hash=hash_token(raw),
                expires_at=token_expiry(TokenPurpose.VERIFY_EMAIL, now),
                consumed_at=None,
                created_at=now,
            )
        )
        queue_email(
            session,
            recipient=recipient,
            template="verify_email",
            payload={"token": raw, "email": recipient},
            now=now,
        )

    def _issue_reset_token(
        self, session: Session, *, user_id: str, recipient: str, now: datetime
    ) -> None:
        raw = new_opaque_token()
        session.add(
            TokenModel(
                id=new_identifier(),
                user_id=user_id,
                purpose=TokenPurpose.RESET_PASSWORD.value,
                token_hash=hash_token(raw),
                expires_at=token_expiry(TokenPurpose.RESET_PASSWORD, now),
                consumed_at=None,
                created_at=now,
            )
        )
        queue_email(
            session,
            recipient=recipient,
            template="reset_password",
            payload={"token": raw, "email": recipient},
            now=now,
        )

    def _consume_token(
        self,
        session: Session,
        *,
        token: str,
        purpose: TokenPurpose,
        now: datetime,
    ) -> TokenModel:
        """Validate and mark a purpose-bound token consumed; never leak which check failed."""
        invalid = ApiError(400, "invalid_token", "The token is invalid or has expired.")
        row = session.scalar(select(TokenModel).where(TokenModel.token_hash == hash_token(token)))
        if row is None:
            raise invalid
        try:
            actual_purpose = TokenPurpose(row.purpose)
        except ValueError as exc:
            raise invalid from exc
        if not is_token_usable(
            actual_purpose=actual_purpose,
            expected_purpose=purpose,
            created_at=as_utc(row.created_at),
            now=now,
            consumed_at=as_utc(row.consumed_at) if row.consumed_at else None,
        ):
            raise invalid
        row.consumed_at = now
        return row

    def _user_or_401(self, session: Session, user_id: str) -> UserModel:
        user = session.get(UserModel, user_id)
        if user is None:
            raise ApiError(401, "unauthorized", "The authenticated account no longer exists.")
        return user

    def _open_sessions(self, session: Session, *, family_id: str) -> list[SessionModel]:
        return list(
            session.scalars(
                select(SessionModel).where(
                    SessionModel.family_id == family_id, SessionModel.revoked_at.is_(None)
                )
            )
        )

    def _create_session(
        self, session: Session, *, user: UserModel, context: RequestContext, now: datetime
    ) -> TokenPair:
        family_id = new_identifier()
        return self._add_session_row(
            session, user=user, context=context, now=now, family_id=family_id
        )

    def _add_session_row(
        self,
        session: Session,
        *,
        user: UserModel,
        context: RequestContext,
        now: datetime,
        family_id: str,
    ) -> TokenPair:
        raw = new_opaque_token()
        expires_at, absolute_expires_at = refresh_expiries(now, self._settings)
        session.add(
            SessionModel(
                id=new_identifier(),
                user_id=user.id,
                family_id=family_id,
                refresh_token_hash=hash_token(raw),
                expires_at=expires_at,
                absolute_expires_at=absolute_expires_at,
                revoked_at=None,
                consumed_at=None,
                last_used_at=now,
                created_at=now,
                user_agent_hash=context.user_agent_hash,
                ip_hash=context.ip_hash,
            )
        )
        access_token = issue_access_token(
            user_id=user.id,
            role=user.role,
            email_verified=user.email_verified_at is not None,
            family_id=family_id,
            settings=self._settings,
            now=now,
        )
        return TokenPair(access_token=access_token, refresh_token=raw)

    # --- use cases -----------------------------------------------------------

    def register(
        self,
        session: Session,
        *,
        email: str,
        password: str,
        context: RequestContext,
        now: datetime,
    ) -> RegisteredUser:
        normalized = self._validated_email(email)
        self._validated_password(password)
        user = UserModel(
            id=new_identifier(),
            email=normalized,
            password_hash=hash_password(password),
            role="Member",
            status="active",
            email_verified_at=None,
            created_at=now,
            updated_at=now,
        )
        session.add(user)
        self._issue_verification_token(session, user_id=user.id, recipient=normalized, now=now)
        record_event(session, event_type="registered", context=context, now=now, user_id=user.id)
        try:
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise ApiError(
                409, "email_already_registered", "An account with that email already exists."
            ) from exc
        self._dispatch(session, now)
        return RegisteredUser(id=user.id, email=user.email, role=user.role, email_verified=False)

    def verify_email(
        self, session: Session, *, token: str, context: RequestContext, now: datetime
    ) -> None:
        token_row = self._consume_token(
            session, token=token, purpose=TokenPurpose.VERIFY_EMAIL, now=now
        )
        user = self._user_or_401(session, token_row.user_id)
        user.email_verified_at = now
        user.updated_at = now
        record_event(
            session, event_type="email_verified", context=context, now=now, user_id=user.id
        )
        session.commit()

    def resend_verification(
        self, session: Session, *, email: str, context: RequestContext, now: datetime
    ) -> None:
        normalized = self._best_effort_email(email)
        key = f"resend:{hash_value(normalized)}"
        check_rate_limit(session, key=key, limit_key=LimitKey.RESEND_VERIFICATION, now=now)
        user = session.scalar(select(UserModel).where(UserModel.email == normalized))
        if user is not None and user.email_verified_at is None:
            self._issue_verification_token(session, user_id=user.id, recipient=user.email, now=now)
        record_event(
            session,
            event_type="verification_resent",
            context=context,
            now=now,
            user_id=user.id if user is not None else None,
        )
        record_rate_limit_event(session, key=key, limit_key=LimitKey.RESEND_VERIFICATION, now=now)
        session.commit()
        self._dispatch(session, now)

    def login(
        self,
        session: Session,
        *,
        email: str,
        password: str,
        context: RequestContext,
        now: datetime,
    ) -> TokenPair:
        normalized = self._best_effort_email(email)
        key = f"login:{hash_value(normalized)}:{context.ip_hash}"
        check_rate_limit(session, key=key, limit_key=LimitKey.LOGIN, now=now)

        user = session.scalar(select(UserModel).where(UserModel.email == normalized))
        supplied_hash = user.password_hash if user is not None else _dummy_password_hash()
        if user is None or not verify_password(password, supplied_hash):
            record_event(
                session,
                event_type="login_failed",
                context=context,
                now=now,
                user_id=user.id if user is not None else None,
            )
            record_rate_limit_event(session, key=key, limit_key=LimitKey.LOGIN, now=now)
            raise ApiError(401, "invalid_credentials", "Invalid email or password.")

        if user.status != "active":
            raise ApiError(403, "account_disabled", "This account is disabled.")
        if needs_rehash(user.password_hash):
            user.password_hash = hash_password(password)
            user.updated_at = now

        record_rate_limit_event(session, key=key, limit_key=LimitKey.LOGIN, now=now, reset=True)
        tokens = self._create_session(session, user=user, context=context, now=now)
        record_event(
            session, event_type="login_succeeded", context=context, now=now, user_id=user.id
        )
        session.commit()
        return tokens

    def refresh(
        self,
        session: Session,
        *,
        refresh_token: str | None,
        context: RequestContext,
        now: datetime,
    ) -> TokenPair:
        if not refresh_token:
            raise ApiError(401, "invalid_token", "A refresh token is required.")
        row = session.scalar(
            select(SessionModel).where(SessionModel.refresh_token_hash == hash_token(refresh_token))
        )
        if row is None:
            raise ApiError(401, "invalid_token", "The refresh token is invalid.")
        key = f"refresh:{row.family_id}"
        check_rate_limit(session, key=key, limit_key=LimitKey.REFRESH, now=now)

        if row.revoked_at is not None:
            self._fail_refresh(session, key=key, now=now)
        if not is_refresh_usable(
            issued_at=as_utc(row.created_at),
            last_used_at=as_utc(row.last_used_at),
            absolute_expires_at=as_utc(row.absolute_expires_at),
            now=now,
        ):
            row.revoked_at = now
            self._fail_refresh(session, key=key, now=now)

        if row.consumed_at is not None:
            decision = evaluate_refresh_replay(consumed_at=as_utc(row.consumed_at), now=now)
            if decision.revoke_family:
                for member in self._open_sessions(session, family_id=row.family_id):
                    member.revoked_at = now
                self._fail_refresh(session, key=key, now=now)
            # Inside the grace window: refresh again from the current active session.
            current = session.scalar(
                select(SessionModel).where(
                    SessionModel.family_id == row.family_id,
                    SessionModel.consumed_at.is_(None),
                    SessionModel.revoked_at.is_(None),
                )
            )
            if current is None:
                self._fail_refresh(session, key=key, now=now)
            user = self._user_or_401(session, current.user_id)
            tokens = self._rotate(session, row=current, user=user, now=now)
            record_rate_limit_event(session, key=key, limit_key=LimitKey.REFRESH, now=now)
            session.commit()
            return tokens

        user = self._user_or_401(session, row.user_id)
        tokens = self._rotate(session, row=row, user=user, now=now)
        record_rate_limit_event(session, key=key, limit_key=LimitKey.REFRESH, now=now)
        session.commit()
        return tokens

    def _rotate(
        self, session: Session, *, row: SessionModel, user: UserModel, now: datetime
    ) -> TokenPair:
        """Consume the presented refresh token and issue the next one in the same family."""
        row.consumed_at = now
        row.last_used_at = now
        return self._add_session_row(
            session,
            user=user,
            context=RequestContext(
                ip_hash=row.ip_hash,
                user_agent_hash=row.user_agent_hash,
                correlation_id=None,
            ),
            now=now,
            family_id=row.family_id,
        )

    def _fail_refresh(self, session: Session, *, key: str, now: datetime) -> NoReturn:
        record_rate_limit_event(session, key=key, limit_key=LimitKey.REFRESH, now=now)
        session.commit()
        raise ApiError(401, "invalid_token", "The refresh token is invalid.")

    def logout(
        self,
        session: Session,
        *,
        principal: Principal,
        refresh_token: str | None,
        context: RequestContext,
        now: datetime,
    ) -> None:
        family_id = principal.family_id
        if refresh_token:
            row = session.scalar(
                select(SessionModel).where(
                    SessionModel.refresh_token_hash == hash_token(refresh_token)
                )
            )
            if row is not None:
                family_id = row.family_id
        if family_id is None:
            raise ApiError(401, "unauthorized", "No active session was found to log out.")
        for member in self._open_sessions(session, family_id=family_id):
            member.revoked_at = now
        record_event(
            session,
            event_type="logged_out",
            context=context,
            now=now,
            user_id=principal.user_id,
            metadata={"family_id": family_id},
        )
        session.commit()

    def me(self, session: Session, *, principal: Principal) -> UserView:
        user = self._user_or_401(session, principal.user_id)
        return UserView(
            id=user.id,
            email=user.email,
            role=user.role,
            email_verified=user.email_verified_at is not None,
            status=user.status,
        )

    def forgot_password(
        self, session: Session, *, email: str, context: RequestContext, now: datetime
    ) -> None:
        normalized = self._best_effort_email(email)
        key = f"forgot:{hash_value(normalized)}"
        check_rate_limit(session, key=key, limit_key=LimitKey.FORGOT_PASSWORD, now=now)
        user = session.scalar(select(UserModel).where(UserModel.email == normalized))
        if user is not None:
            self._issue_reset_token(session, user_id=user.id, recipient=user.email, now=now)
        record_event(
            session,
            event_type="password_reset_requested",
            context=context,
            now=now,
            user_id=user.id if user is not None else None,
        )
        record_rate_limit_event(session, key=key, limit_key=LimitKey.FORGOT_PASSWORD, now=now)
        session.commit()
        self._dispatch(session, now)

    def reset_password(
        self,
        session: Session,
        *,
        token: str,
        new_password: str,
        context: RequestContext,
        now: datetime,
    ) -> None:
        self._validated_password(new_password, field="new_password")
        token_row = self._consume_token(
            session, token=token, purpose=TokenPurpose.RESET_PASSWORD, now=now
        )
        user = self._user_or_401(session, token_row.user_id)
        user.password_hash = hash_password(new_password)
        user.updated_at = now
        for member in session.scalars(
            select(SessionModel).where(
                SessionModel.user_id == user.id, SessionModel.revoked_at.is_(None)
            )
        ):
            member.revoked_at = now
        for outstanding in session.scalars(
            select(TokenModel).where(
                TokenModel.user_id == user.id, TokenModel.consumed_at.is_(None)
            )
        ):
            outstanding.consumed_at = now
        record_event(
            session,
            event_type="password_reset_completed",
            context=context,
            now=now,
            user_id=user.id,
        )
        session.commit()
