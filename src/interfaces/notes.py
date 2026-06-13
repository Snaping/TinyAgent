"""Notes service interface."""
from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class INotesService(Protocol):
    """
    Interface for notes operations.

    Implement this protocol to provide notes functionality for any platform.
    """

    def create_note(
        self, name: str, content: str, folder: str | None = None
    ) -> str:
        """
        Create a new note.

        Args:
            name: The note title.
            content: The note body content (may be HTML).
            folder: Optional folder name.

        Returns:
            Status message.
        """
        ...

    def open_note(
        self,
        name: str,
        folder: str | None = None,
        return_content: bool = False,
    ) -> str:
        """
        Open an existing note by name.

        Args:
            name: The note title to search for.
            folder: Optional folder to search in.
            return_content: If True, return the note's text content.

        Returns:
            Status message or note content if return_content is True.
        """
        ...

    def append_to_note(
        self, name: str, append_content: str, folder: str | None = None
    ) -> str:
        """
        Append content to an existing note.

        Args:
            name: The note title.
            append_content: Content to append.
            folder: Optional folder name.

        Returns:
            Status message.
        """
        ...
