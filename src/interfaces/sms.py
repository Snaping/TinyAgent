"""SMS service interface."""
from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class ISMSService(Protocol):
    """
    Interface for SMS/messaging operations.

    Implement this protocol to provide SMS functionality for any platform.
    """

    def send(self, to: list[str], message: str) -> str:
        """
        Compose (or send) an SMS message.

        Args:
            to: List of recipient phone numbers.
            message: The message body.

        Returns:
            Status message.
        """
        ...
