"""Interface for a reminders service."""
from __future__ import annotations

import abc
import datetime


class IRemindersService(abc.ABC):
    """Create reminders."""

    @abc.abstractmethod
    def create_reminder(
        self,
        name: str,
        due_date: datetime.datetime,
        notes: str,
        list_name: str,
        priority: int,
        all_day: bool,
    ) -> str:
        """Create a reminder and return a status string."""
