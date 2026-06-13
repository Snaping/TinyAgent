"""Interface for a file-search / spotlight service."""
from __future__ import annotations

import abc


class ISpotlightService(abc.ABC):
    """Locate and open files by name."""

    @abc.abstractmethod
    def open(self, file_name: str) -> str:
        """Open ``file_name`` and return its resolved path."""
