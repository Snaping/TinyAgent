"""Maps service interface."""
from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class IMapsService(Protocol):
    """
    Interface for maps and directions operations.

    Implement this protocol to provide maps functionality for any platform.
    """

    def open_location(self, query: str) -> str:
        """
        Open a location in the maps application.

        Args:
            query: A place name, address, or coordinates.

        Returns:
            The URL of the opened location.
        """
        ...

    def show_directions(
        self,
        end: str,
        start: str = "",
        transport: str = "d",
    ) -> str:
        """
        Show directions between two locations.

        Args:
            end: Destination location.
            start: Starting location (empty = current location).
            transport: Transport mode - 'd' (driving), 'w' (walking), 'r' (transit).

        Returns:
            The URL showing the directions.
        """
        ...
