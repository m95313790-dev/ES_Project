"""Cross-cutting identity helpers: request context, rate limits, audit, and email outbox."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import ApiError
from app.domain.identity.ports import EmailSender
from app.domain.identity.rate_limit import LimitKey, is_rate_limit_exceeded, window_has_expired
from app.repositories.identity.models import AuthEventModel, EmailOutboxModel, RateLimitModel

from .tokens import new_identifier


@dataclass(frozen=True, slots=True)
class RequestContext:
    """Non-sensitive request metadata recorded in audit events."""

    ip_hash: str | None = None
    user_agent_hash: str | None = None
    correlation_id: str | None = None


def hash_value(value: str | None) -> str | None:
    """Return a SHA-256 digest of a value, or None when absent (never store raw values)."""
    if not value:
        return None
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def as_utc(value: datetime) -> datetime:
    """Normalize a database datetime (naive under SQLite) to an aware UTC instant."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def record_event(
    session: Session,
    *,
    event_type: str,
    context: RequestContext,
    now: datetime,
    user_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    """Append an authentication audit row containing no secrets."""
    session.add(
        AuthEventModel(
            id=new_identifier(),
            user_id=user_id,
            event_type=event_type,
            correlation_id=context.correlation_id,
            ip_hash=context.ip_hash,
            user_agent_hash=context.user_agent_hash,
            metadata_json=json.dumps(metadata or {}, separators=(",", ":")),
            created_at=now,
        )
    )


def check_rate_limit(session: Session, *, key: str, limit_key: LimitKey, now: datetime) -> None:
    """Raise ``429 rate_limited`` when the current window is already exhausted."""
    row = session.get(RateLimitModel, key)
    if row is None:
        return
    window_start = as_utc(row.window_start)
    if window_has_expired(window_start=window_start, now=now, key=limit_key):
        return
    if is_rate_limit_exceeded(key=limit_key, count=row.count, window_start=window_start, now=now):
        raise ApiError(429, "rate_limited", "Too many requests. Please try again later.")


def record_rate_limit_event(
    session: Session,
    *,
    key: str,
    limit_key: LimitKey,
    now: datetime,
    reset: bool = False,
) -> None:
    """Increment or reset a rate-limit counter and persist it in its own short transaction."""
    row = session.get(RateLimitModel, key)
    if row is None:
        session.add(
            RateLimitModel(
                key=key,
                window_start=now,
                count=0 if reset else 1,
                updated_at=now,
            )
        )
    elif reset or window_has_expired(window_start=as_utc(row.window_start), now=now, key=limit_key):
        row.window_start = now
        row.count = 0 if reset else 1
        row.updated_at = now
    else:
        row.count += 1
        row.updated_at = now
    session.commit()


def queue_email(
    session: Session,
    *,
    recipient: str,
    template: str,
    payload: dict[str, Any],
    now: datetime,
) -> None:
    """Persist an outbox row inside the originating transaction."""
    session.add(
        EmailOutboxModel(
            id=new_identifier(),
            recipient=recipient,
            template=template,
            payload_json=json.dumps(payload, separators=(",", ":")),
            attempts=0,
            created_at=now,
        )
    )


def dispatch_pending_emails(
    session: Session, *, sender: EmailSender, settings: Settings, now: datetime
) -> None:
    """Send committed outbox messages outside any transaction and record the outcome."""
    pending = list(
        session.scalars(
            select(EmailOutboxModel)
            .where(
                EmailOutboxModel.sent_at.is_(None),
                # Exhausted messages stay for review; due messages respect the backoff window.
                EmailOutboxModel.attempts < settings.outbox_max_attempts,
                or_(
                    EmailOutboxModel.next_attempt_at.is_(None),
                    EmailOutboxModel.next_attempt_at <= now,
                ),
            )
            .order_by(EmailOutboxModel.created_at)
        )
    )
    # End the read transaction before any network I/O so no row lock is held during send.
    session.commit()

    for message in pending:
        try:
            sender.send(
                recipient=message.recipient,
                template=message.template,
                payload=dict(json.loads(message.payload_json)),
            )
            message.sent_at = now
            message.last_error_code = None
        except Exception as exc:  # vendor failures are contained at this adapter boundary
            message.attempts += 1
            message.last_error_code = type(exc).__name__[:64]
            if message.attempts < settings.outbox_max_attempts:
                message.next_attempt_at = now + timedelta(minutes=2 ** (message.attempts - 1))
    session.commit()
