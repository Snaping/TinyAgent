"""Interface for a mail service."""
from __future__ import annotations

import abc
from typing import Sequence


class IMailService(abc.ABC):
    """Compose, reply to, forward, and read email."""

    @abc.abstractmethod
    def compose_email(
        self,
        recipients: Sequence[str],
        cc: Sequence[str],
        subject: str,
        content: str,
        attachments: Sequence[str],
    ) -> str:
        """Compose a new email and return a status string."""

    @abc.abstractmethod
    def reply_to_email(
        self,
        cc: Sequence[str],
        content: str,
        attachments: Sequence[str],
    ) -> str:
        """Reply to the currently selected email and return a status string."""

    @abc.abstractmethod
    def forward_email(
        self,
        recipients: Sequence[str],
        cc: Sequence[str],
        attachments: Sequence[str],
    ) -> str:
        """Forward the currently selected email and return a status string."""

    @abc.abstractmethod
    def get_email_content(self) -> str:
        """Return the content of the currently selected email."""
