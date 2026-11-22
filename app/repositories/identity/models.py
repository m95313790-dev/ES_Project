"""Typed SQLAlchemy 2.x models for the identity tables (F-002)."""

from __future__ import annotations

from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class UserModel(Base):
    """An identity account."""

    __tablename__ = "identity_user"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    email: Mapped[str] = mapped_column(sa.String(320), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    role: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    status: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    email_verified_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)


class SessionModel(Base):
    """A refresh-token session belonging to one family."""

    __tablename__ = "identity_session"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(sa.String(36), nullable=False, index=True)
    family_id: Mapped[str] = mapped_column(sa.String(36), nullable=False, index=True)
    refresh_token_hash: Mapped[str] = mapped_column(sa.String(64), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    absolute_expires_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    revoked_at: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    consumed_at: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    last_used_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    user_agent_hash: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    ip_hash: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)


class TokenModel(Base):
    """A hashed, purpose-bound verification or reset token."""

    __tablename__ = "identity_token"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(sa.String(36), nullable=False, index=True)
    purpose: Mapped[str] = mapped_column(sa.String(24), nullable=False)
    token_hash: Mapped[str] = mapped_column(sa.String(64), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    consumed_at: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)


class EmailOutboxModel(Base):
    """An email that must be dispatched after the originating transaction committed."""

    __tablename__ = "identity_email_outbox"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    recipient: Mapped[str] = mapped_column(sa.String(320), nullable=False)
    template: Mapped[str] = mapped_column(sa.String(64), nullable=False)
    payload_json: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    attempts: Mapped[int] = mapped_column(sa.Integer(), nullable=False, default=0)
    next_attempt_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )
    sent_at: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    last_error_code: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)


class RateLimitModel(Base):
    """A per-key rate-limit counter."""

    __tablename__ = "identity_rate_limit"

    key: Mapped[str] = mapped_column(sa.String(200), primary_key=True)
    window_start: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    count: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)


class AuthEventModel(Base):
    """An audit record for authentication events."""

    __tablename__ = "identity_auth_event"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True)
    event_type: Mapped[str] = mapped_column(sa.String(64), nullable=False)
    correlation_id: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    ip_hash: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    user_agent_hash: Mapped[str | None] = mapped_column(sa.String(64), nullable=True)
    metadata_json: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
