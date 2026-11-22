"""Password policy and Argon2id hashing (no ORM or HTTP dependencies)."""

from __future__ import annotations

import unicodedata

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 128

#: Offline deny-list; replacing it with a breached-password service requires a new ADR.
COMMON_PASSWORDS = frozenset(
    {
        "password1234",
        "password123",
        "letmein1234",
        "qwerty12345",
        "admin12345",
        "123456789012",
        "welcome1234",
        "iloveyou123",
    }
)

_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65_536,  # 64 MiB
    parallelism=1,
    hash_len=32,
    salt_len=16,
)


class InvalidPasswordError(ValueError):
    """Raised when a password violates the approved policy."""


def normalize_password(password: str) -> str:
    """Apply NFKC normalization before validation and hashing."""
    return unicodedata.normalize("NFKC", password)


def validate_password(password: str) -> None:
    """Enforce the F-002 password policy; raise on the first violation."""
    normalized = normalize_password(password)
    length = len(normalized)

    if not MIN_PASSWORD_LENGTH <= length <= MAX_PASSWORD_LENGTH:
        raise InvalidPasswordError(
            f"Password must be {MIN_PASSWORD_LENGTH}-{MAX_PASSWORD_LENGTH} characters long."
        )
    if normalized.isspace():
        raise InvalidPasswordError("Password must not be whitespace only.")
    if not any(character.isalpha() for character in normalized):
        raise InvalidPasswordError("Password must contain at least one letter.")
    if not any(character.isdigit() for character in normalized):
        raise InvalidPasswordError("Password must contain at least one digit.")
    if normalized.lower() in COMMON_PASSWORDS:
        raise InvalidPasswordError("Password is too common; choose a different one.")


def hash_password(password: str) -> str:
    """Hash a normalized password with Argon2id."""
    return _hasher.hash(normalize_password(password))


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against an Argon2id hash without raising on mismatch."""
    try:
        return bool(_hasher.verify(password_hash, normalize_password(password)))
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:
    """Report whether a stored hash uses outdated Argon2id parameters."""
    return bool(_hasher.check_needs_rehash(password_hash))
