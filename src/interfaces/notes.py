"""Interface for a notes service."""
from __future__ import annotations

import abc


class INotesService(abc.ABC):
    """Create, open, and append to notes."""

    @abc.abstractmethod
    def create_note(self, name: str, content: str, folder: str) -> str:
        """Create a note and return a status string."""

    @abc.abstractmethod
    def open_note(
        self, name: str, folder: str, return_content: bool = False
    ) -> str:
        """Open a note; return its content when ``return_content`` is True."""

    @abc.abstractmethod
    def append_to_note(self, name: str, content: str, folder: str) -> str:
        """Append to an existing note and return a status string."""
