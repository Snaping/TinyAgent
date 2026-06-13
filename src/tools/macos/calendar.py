"""Calendar tools."""
from __future__ import annotations

import datetime
from typing import Any

from src.tools.macos._helpers import (
    MacOSTool,
    as_list,
    ensure_email_formatting,
    get_datetime,
)
from src.tools.registry import register_tool


@register_tool
class CreateCalendarEventTool(MacOSTool):
    """create_calendar_event(title: str, start_date: str, end_date: str, location: str, invitees: list[str], notes: str, calendar: str) -> str
     - Create a calendar event.
     - The format for start_date and end_date is 'YYYY-MM-DD HH:MM:SS'.
     - For invitees, you need a list of email addresses; use an empty list if not applicable.
     - For location, notes, and calendar, use an empty string or None if not applicable.
     - Returns the status of the event creation.
    """

    async def arun(
        self,
        title: str,
        start_date: str,
        end_date: str,
        location: str,
        invitees: list[str],
        notes: str,
        calendar: str,
    ) -> str:
        adapter = self._get_adapter()

        # Default to a one-hour event around now when dates are missing/invalid.
        start = get_datetime(start_date)
        end = get_datetime(end_date)
        if start is None and end is None:
            start = datetime.datetime.now()
            end = start + datetime.timedelta(hours=1)
        elif start is None:
            end = datetime.datetime.fromisoformat(end_date)
            start = end - datetime.timedelta(hours=1)
        elif end is None:
            start = datetime.datetime.fromisoformat(start_date)
            end = start + datetime.timedelta(hours=1)

        args: dict[str, Any] = {"title": title, "start_date": start, "end_date": end}
        if location:
            args["location"] = location
        if notes:
            args["notes"] = notes
        if calendar and "None" not in calendar:
            args["calendar"] = calendar
        args["invitees"] = ensure_email_formatting(as_list(invitees), adapter)

        return adapter.calendar.create_event(**args)
