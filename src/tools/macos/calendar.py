"""MacOS Calendar tool using AppleScript."""
from __future__ import annotations

import datetime
import subprocess
from typing import ClassVar, Optional

from src.tools.base import BaseTool
from src.tools.registry import register_tool
from src.tools.macos.apple_script_runner import (
    ensure_macos,
    run_applescript,
    run_applescript_capture,
)


class MacOSCalendarService:
    """MacOS implementation of ICalendarService using AppleScript."""

    def __init__(self) -> None:
        self.calendar_app = "Calendar"

    def create_event(
        self,
        title: str,
        start_date: datetime.datetime,
        end_date: datetime.datetime,
        location: str = "",
        invitees: list[str] | None = None,
        notes: str = "",
        calendar: str | None = None,
    ) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        if invitees is None:
            invitees = []

        applescript_start_date = start_date.strftime("%B %d, %Y %I:%M:%S %p")
        applescript_end_date = end_date.strftime("%B %d, %Y %I:%M:%S %p")

        if calendar is not None:
            script = f"""
            tell application "{self.calendar_app}"
                set calendarExists to name of calendars contains "{calendar}"
            end tell
            """
            exists = run_applescript(script)
            if not exists:
                calendar = self._get_first_calendar()
                if calendar is None:
                    return f"Can't find the calendar named {calendar}. Please try again and specify a valid calendar name."
        elif calendar is None:
            calendar = self._get_first_calendar()
            if calendar is None:
                return "Can't find a default calendar. Please try again and specify a calendar name."

        invitees_script = []
        for invitee in invitees:
            invitees_script.append(
                f'make new attendee at theEvent with properties {{email:"{invitee}"}}'
            )
        invitees_script_str = "".join(invitees_script)

        script = f"""
        tell application "System Events"
            set calendarIsRunning to (name of processes) contains "{self.calendar_app}"
            if calendarIsRunning then
                tell application "{self.calendar_app}" to activate
            else
                tell application "{self.calendar_app}" to launch
                delay 1
                tell application "{self.calendar_app}" to activate
            end if
        end tell
        tell application "{self.calendar_app}"
            tell calendar "{calendar}"
                set startDate to date "{applescript_start_date}"
                set endDate to date "{applescript_end_date}"
                set theEvent to make new event at end with properties {{summary:"{title}", start date:startDate, end date:endDate, location:"{location}", description:"{notes}"}}
                {invitees_script_str}
                switch view to day view
                show theEvent
            end tell
            tell application "{self.calendar_app}" to reload calendars
        end tell
        """

        try:
            run_applescript(script)
            return f'Event created successfully in the "{calendar}" calendar.'
        except subprocess.CalledProcessError as e:
            return str(e)

    def _get_first_calendar(self) -> str | None:
        script = f"""
            tell application "System Events"
                set calendarIsRunning to (name of processes) contains "{self.calendar_app}"
                if calendarIsRunning is false then
                    tell application "{self.calendar_app}" to launch
                    delay 1
                end if
            end tell
            tell application "{self.calendar_app}"
                set firstCalendarName to name of first calendar
            end tell
            return firstCalendarName
        """
        stdout, _ = run_applescript_capture(script)
        if stdout:
            return stdout.strip()
        return None


@register_tool
class CreateCalendarEventTool(BaseTool):
    """Create a calendar event.
    The format for start_date and end_date is 'YYYY-MM-DD HH:MM:SS'.
    For invitees, you need a list of email addresses; use an empty list if not applicable.
    For location, notes, and calendar, use an empty string or None if not applicable.
    Returns the status of the event creation."""

    name: ClassVar[str] = "create_calendar_event"

    def __init__(self, calendar_service: Optional[object] = None) -> None:
        self._service = calendar_service or MacOSCalendarService()

    async def _arun(
        self,
        title: str,
        start_date: str,
        end_date: str,
        location: str = "",
        invitees: list[str] | None = None,
        notes: str = "",
        calendar: str = "",
    ) -> str:
        # Parse dates
        start = _parse_datetime(start_date)
        end = _parse_datetime(end_date)
        if start is None and end is None:
            start = datetime.datetime.now()
            end = start + datetime.timedelta(hours=1)
        elif start is None:
            end = datetime.datetime.fromisoformat(end_date)
            start = end - datetime.timedelta(hours=1)
        elif end is None:
            start = datetime.datetime.fromisoformat(start_date)
            end = start + datetime.timedelta(hours=1)

        cal = calendar if calendar and "None" not in calendar else None

        return self._service.create_event(
            title=title,
            start_date=start,
            end_date=end,
            location=location or "",
            invitees=invitees or [],
            notes=notes or "",
            calendar=cal,
        )


def _parse_datetime(date_str: str | None) -> datetime.datetime | None:
    if not date_str:
        return None
    try:
        return datetime.datetime.fromisoformat(date_str)
    except ValueError:
        return None
