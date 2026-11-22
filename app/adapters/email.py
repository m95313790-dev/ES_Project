"""SMTP implementation of the identity ``EmailSender`` port (F-002 / ADR-0003)."""

from __future__ import annotations

import logging
import smtplib
from email.message import EmailMessage

from app.core.config import Settings

logger = logging.getLogger(__name__)

_SUBJECTS = {
    "verify_email": "Verify your library email address",
    "reset_password": "Reset your library password",
}


class SmtpEmailSender:
    """Send transactional identity emails using the standard-library SMTP client."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def send(self, *, recipient: str, template: str, payload: dict[str, object]) -> None:
        """Deliver a templated email whose token lives only in the link fragment."""
        token = str(payload.get("token", ""))
        link = f"{self._settings.frontend_base_url}/#{template}?token={token}"
        subject = _SUBJECTS.get(template, "Your library account")

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self._settings.email_from
        message["To"] = recipient
        message.set_content(
            f"Open this link to continue: {link}\n\n"
            "If you did not request this, you can ignore this message.\n"
        )

        with smtplib.SMTP(self._settings.smtp_host, self._settings.smtp_port, timeout=10) as smtp:
            if self._settings.smtp_username:
                smtp.login(self._settings.smtp_username, self._settings.smtp_password)
            smtp.send_message(message)
        # Deliberately do not log the token, recipient, or message body.
        logger.info("Dispatched identity email (template=%s)", template)
