"""Platform adapter selection.

:func:`get_platform_adapter` is the dependency-injection seam used by tools: it
returns the :class:`~src.platforms.base.PlatformAdapter` for the current OS.
Tests typically monkeypatch this function to inject a fake adapter.
"""
from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from src.platforms.base import PlatformAdapter

if TYPE_CHECKING:
    from src.config.settings import Settings


def get_platform_adapter(settings: "Settings | None" = None) -> PlatformAdapter:
    """Return the :class:`PlatformAdapter` for the host operating system.

    Selection is by :data:`sys.platform`:

    * ``"darwin"`` -> :class:`~src.platforms.macos.MacOSAdapter`

    Any other platform raises :class:`NotImplementedError`. See
    ``CONTRIBUTING.md`` ("Adding a new OS") for how to implement an adapter.
    """
    platform = sys.platform
    if platform == "darwin":
        from src.platforms.macos import MacOSAdapter

        return MacOSAdapter()
    raise NotImplementedError(
        f"No PlatformAdapter is registered for platform {platform!r}. "
        "Implement one by subclassing PlatformAdapter and providing the service "
        "interfaces (see CONTRIBUTING.md, 'Adding a new OS')."
    )


__all__ = ["PlatformAdapter", "get_platform_adapter"]
