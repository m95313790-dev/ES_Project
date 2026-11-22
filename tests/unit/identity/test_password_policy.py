"""F-002 Red: password policy boundaries and Argon2id hashing contract."""

from __future__ import annotations

import pytest


def _validate(value: str) -> None:
    from app.domain.identity.password import validate_password

    validate_password(value)


def test_password_below_minimum_length_is_rejected() -> None:
    from app.domain.identity.password import InvalidPasswordError

    with pytest.raises(InvalidPasswordError):
        _validate("Abcdef1")  # 7 characters


def test_password_at_minimum_length_is_accepted() -> None:
    _validate("Abcdefghijk1")  # 12 characters


def test_password_above_minimum_length_is_accepted() -> None:
    _validate("Abcdefghijkl1")  # 13 characters


def test_password_at_maximum_length_is_accepted() -> None:
    _validate("A1" + "b" * 126)


def test_password_above_maximum_length_is_rejected() -> None:
    from app.domain.identity.password import InvalidPasswordError

    with pytest.raises(InvalidPasswordError):
        _validate("A1" + "b" * 127)


def test_password_without_digit_is_rejected() -> None:
    from app.domain.identity.password import InvalidPasswordError

    with pytest.raises(InvalidPasswordError):
        _validate("Abcdefghijkl")


def test_password_without_letter_is_rejected() -> None:
    from app.domain.identity.password import InvalidPasswordError

    with pytest.raises(InvalidPasswordError):
        _validate("123456789012")


def test_common_password_is_rejected() -> None:
    from app.domain.identity.password import InvalidPasswordError

    with pytest.raises(InvalidPasswordError):
        _validate("Password1234")


def test_whitespace_only_password_is_rejected() -> None:
    from app.domain.identity.password import InvalidPasswordError

    with pytest.raises(InvalidPasswordError):
        _validate("              ")


def test_nfkc_equivalent_password_is_normalized_before_validation() -> None:
    _validate("Ａｂｃｄｅｆｇｈｉｊｋ１")  # fullwidth, NFKC -> Abcdefghijk1
