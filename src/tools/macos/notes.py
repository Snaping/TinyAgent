"""MacOS Notes tools using AppleScript."""
from __future__ import annotations

import difflib
import subprocess
from typing import ClassVar, Optional

from bs4 import BeautifulSoup

from src.tools.base import BaseTool
from src.tools.registry import register_tool
from src.tools.macos.apple_script_runner import (
    ensure_macos,
    run_applescript,
    run_applescript_capture,
)


class MacOSNotesService:
    """MacOS implementation of INotesService using AppleScript."""

    _DEFAULT_FOLDER = "Notes"

    def __init__(self) -> None:
        self.notes_app = "Notes"

    def create_note(self, name: str, content: str, folder: str | None = None) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        folder_line = self._get_folder_line(folder)
        html_content = content.replace('"', '\\"').replace("'", "\u2019")

        script = f"""
        tell application "{self.notes_app}"
            tell account "iCloud"
                {folder_line}
                    set newNote to make new note with properties {{body:"{html_content}"}}
                end tell
            end tell
            activate
            tell application "System Events"
                tell process "Notes"
                    set frontmost to true
                    delay 0.5
                end tell
            end tell
            tell application "{self.notes_app}"
                show newNote
            end tell
        end tell
        """
        try:
            run_applescript(script)
            return "Note created and focused successfully."
        except subprocess.CalledProcessError as e:
            return str(e)

    def open_note(
        self, name: str, folder: str | None = None, return_content: bool = False,
    ) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        folder_line = self._get_folder_line(folder)
        content_line = "return body of theNote" if return_content else 'return "Note opened successfully."'

        script_direct = f"""
        tell application "{self.notes_app}"
            tell account "iCloud"
                {folder_line}
                    set matchingNotes to notes whose name is "{name}"
                    if length of matchingNotes > 0 then
                        set theNote to item 1 of matchingNotes
                        show theNote
                        {content_line}
                    else
                        return "No exact match found."
                    end if
                end tell
            end tell
        end tell
        """
        try:
            stdout, _ = run_applescript_capture(script_direct)
            if "Note opened successfully" in stdout or "No exact match found" not in stdout:
                if return_content:
                    return self._convert_note_to_text(stdout.strip())
                return stdout.strip()

            note_to_open = self._do_fuzzy_matching(name)
            script_focus = f"""
            tell application "{self.notes_app}"
                tell account "iCloud"
                    {folder_line}
                        set theNote to first note whose name is "{note_to_open}"
                        show theNote
                        {content_line}
                    end tell
                end tell
                activate
            end tell
            """
            result = run_applescript(script_focus)
            if return_content:
                return self._convert_note_to_text(result.strip())
            return result.strip()
        except subprocess.CalledProcessError as e:
            return f"Error: {str(e)}"

    def append_to_note(self, name: str, append_content: str, folder: str | None = None) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        folder_line = self._get_folder_line(folder)
        script_find = f"""
        tell application "{self.notes_app}"
            tell account "iCloud"
                {folder_line}
                    set matchingNotes to notes whose name is "{name}"
                    if length of matchingNotes > 0 then
                        set theNote to item 1 of matchingNotes
                        return name of theNote
                    else
                        return "No exact match found."
                    end if
                end tell
            end tell
        end tell
        """
        try:
            note_name, _ = run_applescript_capture(script_find)
            note_name = note_name.strip()
            if "No exact match found" in note_name or not note_name:
                note_name = self._do_fuzzy_matching(name)
                if note_name == "No notes found after fuzzy matching.":
                    return "No notes found after fuzzy matching."

            html_content = append_content.replace('"', '\\"').replace("'", "\u2019")
            script_append = f"""
            tell application "{self.notes_app}"
                tell account "iCloud"
                    {folder_line}
                        set theNote to first note whose name is "{note_name}"
                        set body of theNote to (body of theNote) & "<br>{html_content}"
                        show theNote
                    end tell
                end tell
            end tell
            """
            run_applescript(script_append)
            return f"Content appended to note '{name}' successfully."
        except subprocess.CalledProcessError as e:
            return f"Error: {str(e)}"

    def _get_folder_line(self, folder: str | None) -> str:
        if folder and self._check_folder_exists(folder):
            return f'tell folder "{folder}"'
        return f'tell folder "{self._DEFAULT_FOLDER}"'

    def _do_fuzzy_matching(self, name: str) -> str:
        script = f"""
            tell application "{self.notes_app}"
                tell account "iCloud"
                    set noteList to name of every note
                end tell
            end tell
        """
        note_names_str, _ = run_applescript_capture(script)
        note_names = note_names_str.split(", ")
        closest = difflib.get_close_matches(name, note_names, n=1, cutoff=0.0)
        if not closest:
            return "No notes found after fuzzy matching."
        return closest[0]

    def _check_folder_exists(self, folder: str) -> bool:
        script = f"""
        tell application "{self.notes_app}"
            set folderExists to false
            set folderName to "{folder}"
            if folderName is not "" then
                repeat with eachFolder in folders
                    if name of eachFolder is folderName then
                        set folderExists to true
                        exit repeat
                    end if
                end repeat
            end if
            return folderExists
        end tell
        """
        result, _ = run_applescript_capture(script)
        return result.strip() == "true"

    @staticmethod
    def _convert_note_to_text(note_html: str) -> str:
        soup = BeautifulSoup(note_html, "html.parser")
        return soup.get_text().strip()


@register_tool
class CreateNoteTool(BaseTool):
    """Create a new note with a name (title), content (body), and optional folder.
    Returns the status of the note creation."""

    name: ClassVar[str] = "create_note"

    def __init__(
        self,
        notes_service: Optional[object] = None,
        notes_agent: Optional[object] = None,
    ) -> None:
        self._service = notes_service or MacOSNotesService()
        self._notes_agent = notes_agent

    async def _arun(self, name: str, content: str, folder: str = "") -> str:
        from src.tiny_agent.models import NotesMode

        processed_content = content
        if self._notes_agent:
            processed_content = await self._notes_agent(name, content, mode=NotesMode.NEW)
        return self._service.create_note(name, processed_content, folder or None)


@register_tool
class OpenNoteTool(BaseTool):
    """Open an existing note by name and optionally return its content.
    If folder is specified, searches only that folder."""

    name: ClassVar[str] = "open_note"

    def __init__(self, notes_service: Optional[object] = None) -> None:
        self._service = notes_service or MacOSNotesService()

    async def _arun(self, name: str, folder: str = "") -> str:
        return self._service.open_note(name, folder or None, return_content=True)


@register_tool
class AppendNoteContentTool(BaseTool):
    """Append content to an existing note by name.
    If folder is specified, searches only that folder."""

    name: ClassVar[str] = "append_note_content"

    def __init__(
        self,
        notes_service: Optional[object] = None,
        notes_agent: Optional[object] = None,
    ) -> None:
        self._service = notes_service or MacOSNotesService()
        self._notes_agent = notes_agent

    async def _arun(self, name: str, content: str, folder: str = "") -> str:
        from src.tiny_agent.models import NotesMode

        prev_content = self._service.open_note(name, folder or None, return_content=True)
        processed = content
        if self._notes_agent:
            processed = await self._notes_agent(
                name, content, prev_content=prev_content, mode=NotesMode.APPEND,
            )
        return self._service.append_to_note(name, processed, folder or None)
