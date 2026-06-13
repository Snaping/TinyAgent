"""MacOS platform adapter.

Wraps the legacy AppleScript-backed tools in ``src/tiny_agent/tools`` and exposes
them through the service interfaces. All legacy imports are performed lazily
(inside the service properties) so that merely importing this module on a
non-MacOS host does not pull in AppleScript-only code; ``get_platform_adapter``
only instantiates this adapter when running on ``darwin``.
"""
from __future__ import annotations

from functools import cached_property

from src.interfaces.maps import IMapsService
from src.platforms.base import PlatformAdapter


class _MapsShim(IMapsService):
    """Adapt the legacy ``Maps`` tool to :class:`IMapsService`.

    The legacy ``show_directions`` expects a ``TransportationOptions`` enum,
    whereas the interface passes the transport as a plain string; this shim
    converts it (and drops unknown/empty values), keeping the modular layer free
    of the torch-importing legacy ``models`` module.
    """

    def __init__(self, maps: object) -> None:
        self._maps = maps

    def open_location(self, location: str) -> str:
        return self._maps.open_location(location)

    def show_directions(
        self,
        end: str,
        start: str | None = None,
        transport: str | None = None,
    ) -> str:
        kwargs: dict[str, object] = {"end": end}
        if start:
            kwargs["start"] = start
        if transport:
            from src.tiny_agent.models import TransportationOptions

            if transport in TransportationOptions._value2member_map_:
                kwargs["transport"] = TransportationOptions(transport)
        return self._maps.show_directions(**kwargs)


class MacOSAdapter(PlatformAdapter):
    """Service implementations backed by MacOS AppleScript tools."""

    name = "macos"

    @cached_property
    def mail(self):  # type: ignore[override]
        from src.tiny_agent.tools.mail import Mail

        return Mail()

    @cached_property
    def calendar(self):  # type: ignore[override]
        from src.tiny_agent.tools.calendar import Calendar

        return Calendar()

    @cached_property
    def contacts(self):  # type: ignore[override]
        from src.tiny_agent.tools.contacts import Contacts

        return Contacts()

    @cached_property
    def notes(self):  # type: ignore[override]
        from src.tiny_agent.tools.notes import Notes

        return Notes()

    @cached_property
    def reminders(self):  # type: ignore[override]
        from src.tiny_agent.tools.reminders import Reminders

        return Reminders()

    @cached_property
    def sms(self):  # type: ignore[override]
        from src.tiny_agent.tools.sms import SMS

        return SMS()

    @cached_property
    def maps(self):  # type: ignore[override]
        from src.tiny_agent.tools.maps import Maps

        return _MapsShim(Maps())

    @cached_property
    def spotlight(self):  # type: ignore[override]
        from src.tiny_agent.tools.spotlight_search import SpotlightSearch

        return SpotlightSearch()
