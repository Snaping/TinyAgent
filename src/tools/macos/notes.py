"""Notes tools.

The provided ``content`` is written directly; the legacy LLM note-composition
sub-agent is part of the legacy pipeline, not the modular tool layer.
"""
from __future__ import annotations

from src.tools.macos._helpers import MacOSTool
from src.tools.registry import register_tool


@register_tool
class CreateNoteTool(MacOSTool):
    """create_note(name: str, content: str, folder: str) -> str
     - Creates a new note with the given content.
     - The name is used as the title of the note.
     - The content is the main text of the note.
     - The folder is optional, use an empty string if not applicable.
     - Returns the status of the note creation.
    """

    async def arun(self, name: str, content: str, folder: str) -> str:
        return self._get_adapter().notes.create_note(name, content, folder)


@register_tool
class OpenNoteTool(MacOSTool):
    """open_note(name: str, folder: str) -> str
     - Opens an existing note by its name.
     - If a folder is specified, the note is opened from that folder; otherwise, the default folder.
     - Returns the content of the note.
    """

    async def arun(self, name: str, folder: str) -> str:
        return self._get_adapter().notes.open_note(name, folder, return_content=True)


@register_tool
class AppendNoteContentTool(MacOSTool):
    """append_note_content(name: str, content: str, folder: str) -> str
     - Appends content to an existing note.
     - If a folder is specified, the note is in that folder; otherwise, the default folder.
     - Returns the status of the content appending.
    """

    async def arun(self, name: str, content: str, folder: str) -> str:
        return self._get_adapter().notes.append_to_note(name, content, folder)
