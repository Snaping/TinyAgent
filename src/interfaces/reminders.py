"""Reminders service interface."""
from __future__ import annotations

import datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class IRemindersService(Protocol):
    """
    Interface for reminders operations.

    Implement this protocol to provide reminders functionality for any platform.
    """

    def create_reminder(
        self,
        name: str,
        due_date: datetime.datetime | None = None,
        notes: str = "",
        list_name: str = "",
        priority: int = 0,
        all_day: bool = False,
    ) -> str:
        """
        Create a new reminder.

        Args:
            name: The reminder title.
            due_date: Optional due date/time.
            notes: Optional notes/body text.
            list_name: Optional list/category name.
            priority: Priority level (0 = none, 1 = high, etc.).
            all_day: If True, treat as an all-day reminder.

        Returns:
            Status message.
        """
        ...
