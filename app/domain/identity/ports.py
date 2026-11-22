"""Outbound ports for the identity bounded context."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class EmailSender(Protocol):
    """Send a templated transactional email outside the database transaction."""

    def send(self, *, recipient: str, template: str, payload: dict[str, object]) -> None: ...
