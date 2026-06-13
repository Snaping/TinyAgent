"""MacOS Contacts tools using AppleScript."""
from __future__ import annotations

from typing import ClassVar, Optional

from src.tools.base import BaseTool
from src.tools.registry import register_tool
from src.tools.macos.apple_script_runner import ensure_macos, run_applescript_capture


class MacOSContactsService:
    """MacOS implementation of IContactsService using AppleScript."""

    def get_phone_number(self, contact_name: str) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        script = f"""
        tell application "Contacts"
            set thePerson to first person whose name is "{contact_name}"
            set theNumber to value of first phone of thePerson
            return theNumber
        end tell
        """
        stdout, stderr = run_applescript_capture(script)
        if "Can\u2019t get person" in stderr:
            first_name = contact_name.split(" ")[0]
            names = self.get_full_names_from_first_name(first_name)
            if "No contacts found" in str(names) or len(names) == 0:
                return "No contacts found"
            return self.get_phone_number(names[0])
        return stdout.replace("\n", "")

    def get_email_address(self, contact_name: str) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        script = f"""
        tell application "Contacts"
            set thePerson to first person whose name is "{contact_name}"
            set theEmail to value of first email of thePerson
            return theEmail
        end tell
        """
        stdout, stderr = run_applescript_capture(script)
        if "Can\u2019t get person" in stderr:
            first_name = contact_name.split(" ")[0]
            names = self.get_full_names_from_first_name(first_name)
            if "No contacts found" in str(names) or len(names) == 0:
                return "No contacts found"
            return self.get_email_address(names[0])
        return stdout.replace("\n", "")

    def get_full_names_from_first_name(self, first_name: str) -> list[str] | str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        script = f"""
        tell application "Contacts"
            set matchingPeople to every person whose first name contains "{first_name}"
            set namesList to {{}}
            repeat with aPerson in matchingPeople
                set end of namesList to name of aPerson
            end repeat
            return namesList
        end tell
        """
        names, _ = run_applescript_capture(script)
        names = names.strip()
        if len(names) > 0:
            return list(map(lambda n: n.strip(), names.split(",")))
        return "No contacts found."


@register_tool
class GetPhoneNumberTool(BaseTool):
    """Search for a contact by name and return their phone number.
    If the name doesn't contain digits, it is treated as a contact name lookup."""

    name: ClassVar[str] = "get_phone_number"

    def __init__(self, contacts_service: Optional[object] = None) -> None:
        self._service = contacts_service or MacOSContactsService()

    async def _arun(self, name: str) -> str:
        phone_number = self._service.get_phone_number(contact_name=name)
        if phone_number == "No contacts found" or phone_number.startswith("A contact for"):
            return phone_number
        if len(phone_number) <= 0:
            return "Contact doesn't appear to have a phone number."
        if not phone_number.startswith("+"):
            phone_number = f"+1{phone_number}"
        return phone_number.strip()


@register_tool
class GetEmailAddressTool(BaseTool):
    """Search for a contact by name and return their email address."""

    name: ClassVar[str] = "get_email_address"

    def __init__(self, contacts_service: Optional[object] = None) -> None:
        self._service = contacts_service or MacOSContactsService()

    async def _arun(self, name: str) -> str:
        email = self._service.get_email_address(contact_name=name)
        if email == "No contacts found" or email.startswith("A contact for"):
            return email
        if len(email) <= 0:
            return "Contact doesn't appear to have an email address."
        return email.strip()
