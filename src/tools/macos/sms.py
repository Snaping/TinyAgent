"""SMS tools."""
from __future__ import annotations

from src.tools.macos._helpers import (
    MacOSTool,
    as_list,
    ensure_phone_number_formatting,
)
from src.tools.registry import register_tool


@register_tool
class SendSmsTool(MacOSTool):
    """send_sms(recipients: list[str], message: str) -> str
     - Send an SMS to a list of phone numbers.
     - The recipients argument can be a single phone number or a list of phone numbers.
     - Returns the status of the SMS.
    """

    async def arun(self, recipients: list[str], message: str) -> str:
        adapter = self._get_adapter()
        return adapter.sms.send(
            to=ensure_phone_number_formatting(as_list(recipients), adapter),
            message=message,
        )
