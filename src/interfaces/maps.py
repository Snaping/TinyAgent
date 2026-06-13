"""Interface for a maps service."""
from __future__ import annotations

import abc


class IMapsService(abc.ABC):
    """Open locations and show directions."""

    @abc.abstractmethod
    def open_location(self, location: str) -> str:
        """Open ``location`` and return its URL."""

    @abc.abstractmethod
    def show_directions(
        self,
        end: str,
        start: str | None = None,
        transport: str | None = None,
    ) -> str:
        """Show directions from ``start`` to ``end`` and return a URL.

        ``transport`` is one of the
        :class:`~src.config.enums.TransportationOptions` values
        (``"d"`` driving, ``"w"`` walking, ``"r"`` public transit).
        """
