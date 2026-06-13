"""Reminders tools."""
from __future__ import annotations

import datetime

from src.tools.macos._helpers import MacOSTool, get_datetime
from src.tools.registry import register_tool


@register_tool
class CreateReminderTool(MacOSTool):
    """create_reminder(name: str, due_date: str, notes: str, list_name: str, priority: int, all_day: bool) -> str
     - Creates a new reminder and returns the status of the reminder creation.
     - The format for due_date is 'YYYY-MM-DD HH:MM:SS'. If 'all_day' is True, then the format is 'YYYY-MM-DD'.
     - The list_name is optional, use an empty string if not applicable.
     - The priority is optional and defaults to 0.
     - The all_day parameter is optional and defaults to False.
    """

    async def arun(
        self,
        name: str,
        due_date: str,
        notes: str,
        list_name: str,
        priority: int,
        all_day: bool,
    ) -> str:
        due = get_datetime(due_date) or datetime.datetime.now()
        return self._get_adapter().reminders.create_reminder(
            name=name,
            due_date=due,
            notes=notes,
            list_name=list_name,
            priority=priority,
            all_day=all_day,
        )
