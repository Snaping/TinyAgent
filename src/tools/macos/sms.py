"""MacOS SMS tool using AppleScript keystroke simulation."""
from __future__ import annotations

import subprocess
from typing import ClassVar, Optional

from src.tools.base import BaseTool
from src.tools.registry import register_tool
from src.tools.macos.apple_script_runner import ensure_macos, run_applescript


class MacOSSMSService:
    """MacOS implementation of ISMSService using AppleScript."""

    def __init__(self) -> None:
        self.messages_app = "Messages"

    def send(self, to: list[str], message: str) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        to_script = []
        for recipient in to:
            recipient = recipient.replace("\n", "")
            to_script.append(f"""
                keystroke "{recipient}"
                delay 0.5
                keystroke return
                delay 0.5
            """)
        to_script_str = "".join(to_script)
        escaped_message = message.replace('"', '\\"').replace("'", "\u2019")

        script = f"""
        tell application "System Events"
            tell application "{self.messages_app}"
                activate
            end tell
            tell process "{self.messages_app}"
                set frontmost to true
                delay 0.5
                keystroke "n" using command down
                delay 0.5
                {to_script_str}
                keystroke tab
                delay 0.5
                keystroke "{escaped_message}"
            end tell
        end tell
        """
        try:
            run_applescript(script)
            return "SMS draft composed"
        except subprocess.CalledProcessError as e:
            return f"An error occurred while composing the SMS: {str(e)}"


@register_tool
class SendSMSTool(BaseTool):
    """Send an SMS to a list of phone numbers.
    The recipients argument can be a single number or a list."""

    name: ClassVar[str] = "send_sms"

    def __init__(
        self,
        sms_service: Optional[object] = None,
        contacts_service: Optional[object] = None,
    ) -> None:
        self._service = sms_service or MacOSSMSService()
        self._contacts = contacts_service

    async def _arun(self, recipients: list[str], message: str) -> str:
        from src.tiny_agent.tiny_agent_tools import ensure_phone_number_formatting

        recipients = ensure_phone_number_formatting(
            recipients if isinstance(recipients, list) else [recipients],
            self._contacts,
        )
        return self._service.send(to=recipients, message=message)
