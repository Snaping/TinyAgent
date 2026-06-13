"""Mail service interface."""
from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class IMailService(Protocol):
    """
    Interface for email operations.

    Implement this protocol to provide email functionality for any platform.
    """

    def compose_email(
        self,
        recipients: list[str],
        subject: str,
        content: str,
        attachments: list[str],
        cc: list[str],
    ) -> str:
        """
        Compose a new email (does not send, opens for user review).

        Args:
            recipients: List of recipient email addresses.
            subject: Email subject line.
            content: Email body content.
            attachments: List of file paths to attach.
            cc: List of CC recipient email addresses.

        Returns:
            Status message.
        """
        ...

    def reply_to_email(
        self, content: str, cc: list[str], attachments: list[str]
    ) -> str:
        """
        Reply to the currently selected/viewed email.

        Args:
            content: Reply body content.
            cc: List of CC recipient email addresses.
            attachments: List of file paths to attach.

        Returns:
            Status message.
        """
        ...

    def forward_email(
        self, recipients: list[str], cc: list[str], attachments: list[str]
    ) -> str:
        """
        Forward the currently selected/viewed email.

        Args:
            recipients: List of recipient email addresses.
            cc: List of CC recipient email addresses.
            attachments: List of file paths to attach.

        Returns:
            Status message.
        """
        ...

    def get_email_content(self) -> str:
        """
        Get the content of the currently viewed email.

        Returns:
            The email content as a string, or an error message.
        """
        ...

    def find_and_select_first_email_from(self, sender: str) -> str:
        """
        Find and select the first email from a given sender.

        Args:
            sender: The sender name or email to search for.

        Returns:
            Status message.
        """
        ...
