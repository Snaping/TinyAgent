"""Calendar service interface."""
from __future__ import annotations

import datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class ICalendarService(Protocol):
    """
    Interface for calendar operations.

    Implement this protocol to provide calendar functionality for any platform.
    The MacOS implementation uses AppleScript to interact with Calendar.app.
    A Windows implementation might use the Outlook COM API or Windows Calendar.
    """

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
        """
        Create a new calendar event.

        Args:
            title: The event title.
            start_date: Event start time.
            end_date: Event end time.
            location: Optional location string.
            invitees: Optional list of email addresses to invite.
            notes: Optional notes/description for the event.
            calendar: Optional calendar name. Defaults to the first available calendar.

        Returns:
            Status message indicating success or failure.
        """
        ...
