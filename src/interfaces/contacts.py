"""Contacts service interface."""
from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class IContactsService(Protocol):
    """
    Interface for contacts/address book operations.

    Implement this protocol to provide contacts functionality for any platform.
    """

    def get_phone_number(self, contact_name: str) -> str:
        """
        Look up a contact by name and return their phone number.

        Args:
            contact_name: The full or partial name of the contact.

        Returns:
            The phone number string, or an error/status message.
        """
        ...

    def get_email_address(self, contact_name: str) -> str:
        """
        Look up a contact by name and return their email address.

        Args:
            contact_name: The full or partial name of the contact.

        Returns:
            The email address string, or an error/status message.
        """
        ...

    def get_full_names_from_first_name(self, first_name: str) -> list[str] | str:
        """
        Search for contacts whose first name matches and return their full names.

        Args:
            first_name: The first name to search for.

        Returns:
            A list of matching full names, or an error message string.
        """
        ...
