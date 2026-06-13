"""MacOS Reminders tool using AppleScript."""
from __future__ import annotations

import datetime
import subprocess
from typing import ClassVar, Optional

from src.tools.base import BaseTool
from src.tools.registry import register_tool
from src.tools.macos.apple_script_runner import ensure_macos, run_applescript


class MacOSRemindersService:
    """MacOS implementation of IRemindersService using AppleScript."""

    def __init__(self) -> None:
        self.reminders_app = "Reminders"

    def create_reminder(
        self,
        name: str,
        due_date: datetime.datetime | None = None,
        notes: str = "",
        list_name: str = "",
        priority: int = 0,
        all_day: bool = False,
    ) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        if due_date is not None:
            fmt = "%B %d, %Y" if all_day else "%B %d, %Y %I:%M:%S %p"
            due_date_script = f''', due date:date "{due_date.strftime(fmt)}"'''
        else:
            due_date_script = ""

        notes = notes.replace('"', '\\"').replace("'", "\u2019")
        script = f"""
        tell application "{self.reminders_app}"
            set listExists to false
            set listName to "{list_name}"
            if listName is not "" then
                repeat with eachList in lists
                    if name of eachList is listName then
                        set listExists to true
                        exit repeat
                    end if
                end repeat
            end if
            if listExists then
                tell list "{list_name}"
                    set newReminder to make new reminder with properties {{name:"{name}", body:"{notes}", priority:{priority}{due_date_script}}}
                    activate
                    show newReminder
                end tell
            else
                set newReminder to make new reminder with properties {{name:"{name}", body:"{notes}", priority:{priority}{due_date_script}}}
                activate
                show newReminder
            end if
        end tell
        """
        try:
            run_applescript(script)
            return f"Reminder '{name}' created successfully in the '{list_name}' list."
        except subprocess.CalledProcessError as e:
            return f"Failed to create reminder: {str(e)}"


@register_tool
class CreateReminderTool(BaseTool):
    """Create a new reminder.
    Format for due_date is 'YYYY-MM-DD HH:MM:SS'. If all_day is True, format is 'YYYY-MM-DD'.
    List_name is optional (empty string if not applicable).
    Priority defaults to 0. all_day defaults to False."""

    name: ClassVar[str] = "create_reminder"

    def __init__(self, reminders_service: Optional[object] = None) -> None:
        self._service = reminders_service or MacOSRemindersService()

    async def _arun(
        self,
        name: str,
        due_date: str = "",
        notes: str = "",
        list_name: str = "",
        priority: int = 0,
        all_day: bool = False,
    ) -> str:
        due = None
        if due_date:
            try:
                due = datetime.datetime.fromisoformat(due_date)
            except ValueError:
                due = datetime.datetime.now()
        else:
            due = datetime.datetime.now()

        return self._service.create_reminder(
            name=name,
            due_date=due,
            notes=notes,
            list_name=list_name,
            priority=priority,
            all_day=all_day,
        )
