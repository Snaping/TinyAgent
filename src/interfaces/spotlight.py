"""Spotlight/file search service interface."""
from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class ISpotlightService(Protocol):
    """
    Interface for file search and open operations.

    Implement this protocol to provide file search functionality for any platform.
    On MacOS, this uses Spotlight (mdfind). On Windows, it could use Windows Search.
    """

    def open(self, name_or_path: str) -> str:
        """
        Search for a file by name or path and open it.

        Args:
            name_or_path: A file name to search for, or an absolute path to open directly.

        Returns:
            The file path of the opened file, or an error message.
        """
        ...
