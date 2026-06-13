"""Interface for an SMS service."""
from __future__ import annotations

import abc
from typing import Sequence


class ISMSService(abc.ABC):
    """Send SMS messages."""

    @abc.abstractmethod
    def send(self, to: Sequence[str], message: str) -> str:
        """Send ``message`` to the given recipients and return a status string."""
