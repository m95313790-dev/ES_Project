"""F-002 Red: email normalization and validation rules."""

from __future__ import annotations

import pytest


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("  User@Example.COM ", "user@example.com"),
        ("Üser@EXAMPLE.com", "üser@example.com"),
        ("user+tag@example.com", "user+tag@example.com"),
    ],
)
def test_normalize_email(raw: str, expected: str) -> None:
    from app.domain.identity.email import normalize_email

    assert normalize_email(raw) == expected


@pytest.mark.parametrize("raw", ["", "not-an-email", "user@", "@example.com"])
def test_invalid_email_is_rejected(raw: str) -> None:
    from app.domain.identity.email import InvalidEmailError, normalize_email

    with pytest.raises(InvalidEmailError):
        normalize_email(raw)
