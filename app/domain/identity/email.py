"""Email normalization and validation (pure rules)."""

from __future__ import annotations

import re
import unicodedata

MAX_EMAIL_LENGTH = 320
_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class InvalidEmailError(ValueError):
    """Raised when an email address cannot be normalized to a valid form."""


def normalize_email(raw: str) -> str:
    """Normalize an email address with NFC and lowercase, then validate it."""
    normalized = unicodedata.normalize("NFC", raw.strip()).lower()
    if len(normalized) > MAX_EMAIL_LENGTH or not _EMAIL_PATTERN.fullmatch(normalized):
        raise InvalidEmailError(f"Invalid email address: {raw!r}")
    return normalized
