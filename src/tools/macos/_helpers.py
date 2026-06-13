"""Shared helpers for the MacOS tools.

Provides the adapter-backed tool base (:class:`MacOSTool`) and the input
normalization routines ported from the legacy ``tiny_agent_tools`` module, but
resolving services through a :class:`~src.platforms.base.PlatformAdapter` instead
of the legacy ``Computer``. The leading underscore keeps this module out of
``ToolRegistry.discover_and_load`` (which skips ``_``-prefixed submodules).
"""
from __future__ import annotations

import datetime
import os
import re
from typing import TYPE_CHECKING, Sequence

from src.tools.base import BaseTool

if TYPE_CHECKING:
    from src.platforms.base import PlatformAdapter


class MacOSTool(BaseTool):
    """A :class:`BaseTool` that resolves its services from a platform adapter.

    The adapter can be injected (for tests); otherwise it is resolved lazily on
    first use via :func:`src.platforms.get_platform_adapter`, so importing a tool
    module never triggers OS-specific imports.
    """

    def __init__(self, adapter: "PlatformAdapter | None" = None) -> None:
        self._adapter = adapter

    def _get_adapter(self) -> "PlatformAdapter":
        if self._adapter is not None:
            return self._adapter
        from src.platforms import get_platform_adapter

        return get_platform_adapter()


def get_datetime(date: str | None) -> datetime.datetime | None:
    """Parse an ISO date string, returning ``None`` when empty/invalid."""
    if date is None or len(date) <= 0:
        return None
    try:
        return datetime.datetime.fromisoformat(date)
    except ValueError:
        return None


def ensure_email_formatting(
    emails: Sequence[str], adapter: "PlatformAdapter"
) -> list[str]:
    """Resolve any non-email entries to email addresses via contacts."""
    return [
        email if "@" in email else adapter.contacts.get_email_address(email)
        for email in emails
    ]


def ensure_phone_number_formatting(
    phone_numbers: Sequence[str], adapter: "PlatformAdapter"
) -> list[str]:
    """Resolve any non-numeric entries to phone numbers via contacts."""
    pattern = r"\d+"
    return [
        (
            phone_number
            if re.search(pattern, phone_number) is not None
            else adapter.contacts.get_phone_number(phone_number)
        )
        for phone_number in phone_numbers
    ]


def ensure_file_paths(
    file_paths: Sequence[str], adapter: "PlatformAdapter"
) -> list[str]:
    """Resolve any non-existent paths by searching for them via spotlight."""
    return [
        file_path if os.path.exists(file_path) else adapter.spotlight.open(file_path)
        for file_path in file_paths
    ]


def as_list(value: object) -> list:
    """Normalize a single value or a list into a list."""
    return list(value) if isinstance(value, (list, tuple)) else [value]
