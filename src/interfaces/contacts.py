"""Interface for a contacts service."""
from __future__ import annotations

import abc


class IContactsService(abc.ABC):
    """Look up contact details by name."""

    @abc.abstractmethod
    def get_phone_number(self, contact_name: str) -> str:
        """Return the phone number for ``contact_name`` (or a status string)."""

    @abc.abstractmethod
    def get_email_address(self, contact_name: str) -> str:
        """Return the email address for ``contact_name`` (or a status string)."""
