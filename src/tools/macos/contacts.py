"""Contacts tools."""
from __future__ import annotations

from src.tools.macos._helpers import MacOSTool
from src.tools.registry import register_tool


@register_tool
class GetPhoneNumberTool(MacOSTool):
    """get_phone_number(name: str) -> str
     - Search for a contact by name.
     - Returns the phone number of the contact.
    """

    async def arun(self, name: str) -> str:
        phone_number = self._get_adapter().contacts.get_phone_number(name)

        if phone_number == "No contacts found" or phone_number.startswith(
            "A contact for"
        ):
            return phone_number
        if len(phone_number) <= 0:
            return "Contact doesn't appear to have a phone number."

        # Default to '+1' when no country code is present.
        if not phone_number.startswith("+"):
            phone_number = f"+1{phone_number}"

        return phone_number.strip()


@register_tool
class GetEmailAddressTool(MacOSTool):
    """get_email_address(name: str) -> str
     - Search for a contact by name.
     - Returns the email address of the contact.
    """

    async def arun(self, name: str) -> str:
        email_address = self._get_adapter().contacts.get_email_address(name)

        if email_address == "No contacts found" or email_address.startswith(
            "A contact for"
        ):
            return email_address
        if len(email_address) <= 0:
            return "Contact doesn't appear to have an email address."

        return email_address.strip()
