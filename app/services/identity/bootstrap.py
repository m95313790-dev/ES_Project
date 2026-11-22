"""Offline bootstrap command for the first Admin account (F-002 / R15).

Run with ``python -m app.services.identity.bootstrap --email ADMIN_EMAIL --password-file PATH``.
The password is read from a file or prompt, never from source control or HTTP.
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from getpass import getpass
from pathlib import Path

from sqlalchemy import select

from app.core.config import Settings, get_settings
from app.core.db import create_db_engine, create_session_factory
from app.core.errors import ApiError
from app.domain.identity.email import normalize_email
from app.domain.identity.password import hash_password, validate_password
from app.repositories.identity.models import UserModel

from .tokens import new_identifier


def bootstrap_admin(
    *,
    email: str,
    password: str,
    settings: Settings,
    allow_production: bool = False,
) -> str:
    """Create or update the designated Admin account; print no secret material."""
    if settings.environment == "production" and not allow_production:
        raise ApiError(
            403,
            "forbidden",
            "Refusing to bootstrap an Admin in production without --allow-production.",
        )

    normalized = normalize_email(email)
    validate_password(password)
    now = datetime.now(UTC)

    engine = create_db_engine(settings.database_url)
    try:
        with create_session_factory(engine)() as session:
            user = session.scalar(select(UserModel).where(UserModel.email == normalized))
            if user is None:
                user = UserModel(
                    id=new_identifier(),
                    email=normalized,
                    password_hash=hash_password(password),
                    role="Admin",
                    status="active",
                    email_verified_at=now,
                    created_at=now,
                    updated_at=now,
                )
                session.add(user)
            else:
                user.role = "Admin"
                user.status = "active"
                user.password_hash = hash_password(password)
                user.email_verified_at = now
                user.updated_at = now
            session.commit()
            user_id = user.id
    finally:
        engine.dispose()

    # Print only a non-sensitive identifier; never echo the password or hash.
    print(f"Admin account ready (id={user_id}) for {normalized}")
    return user_id


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Bootstrap the first Admin account.")
    parser.add_argument("--email", required=True, help="Designated administrator email address")
    parser.add_argument("--password-file", help="File containing the out-of-band password")
    parser.add_argument(
        "--allow-production",
        action="store_true",
        help="Explicitly permit running against a production environment",
    )
    args = parser.parse_args(argv)

    if args.password_file:
        password = Path(args.password_file).read_text(encoding="utf-8").strip()
    else:
        password = getpass("Bootstrap password: ")

    bootstrap_admin(
        email=args.email,
        password=password,
        settings=get_settings(),
        allow_production=args.allow_production,
    )


if __name__ == "__main__":
    main()
