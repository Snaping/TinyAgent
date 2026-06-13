"""Interface for a calendar service."""
from __future__ import annotations

import abc
import datetime


class ICalendarService(abc.ABC):
    """Create calendar events."""

    @abc.abstractmethod
    def create_event(
        self,
        title: str,
        start_date: datetime.datetime,
        end_date: datetime.datetime,
        location: str | None = None,
        notes: str | None = None,
        calendar: str | None = None,
        invitees: list[str] | None = None,
    ) -> str:
        """Create an event and return a status string."""
