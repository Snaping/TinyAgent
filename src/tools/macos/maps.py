"""MacOS Maps tools using Apple Maps URLs."""
from __future__ import annotations

import webbrowser
from typing import ClassVar, Optional
from urllib.parse import quote_plus

from src.tools.base import BaseTool
from src.tools.registry import register_tool


class MacOSMapsService:
    """MacOS implementation of IMapsService using Apple Maps URLs."""

    def open_location(self, query: str) -> str:
        base_url = "https://maps.apple.com/?q="
        query_encoded = quote_plus(query)
        full_url = base_url + query_encoded
        webbrowser.open(full_url)
        return f"Location of {query} in Apple Maps: {full_url}"

    def show_directions(
        self, end: str, start: str = "", transport: str = "d"
    ) -> str:
        base_url = "https://maps.apple.com/?"
        start_param = f"saddr={quote_plus(start)}&" if start else ""
        end_encoded = quote_plus(end)
        transport_flag = f"dirflg={transport}"
        full_url = f"{base_url}{start_param}daddr={end_encoded}&{transport_flag}"
        webbrowser.open(full_url)
        return f"Directions to {end} in Apple Maps: {full_url}"


@register_tool
class MapsOpenLocationTool(BaseTool):
    """Open a location in Apple Maps.
    The query can be a place name, address, or coordinates.
    Returns the URL of the location in Apple Maps."""

    name: ClassVar[str] = "maps_open_location"

    def __init__(self, maps_service: Optional[object] = None) -> None:
        self._service = maps_service or MacOSMapsService()

    async def _arun(self, location: str) -> str:
        return self._service.open_location(location)


@register_tool
class MapsShowDirectionsTool(BaseTool):
    """Show directions from start to end location in Apple Maps.
    Transport defaults to 'd' (driving), can be 'w' (walking) or 'r' (transit).
    Start can be empty to use current location."""

    name: ClassVar[str] = "maps_show_directions"

    def __init__(self, maps_service: Optional[object] = None) -> None:
        self._service = maps_service or MacOSMapsService()

    async def _arun(
        self, start_location: str = "", end_location: str = "", transport: str = "d"
    ) -> str:
        valid_transports = {"d", "w", "r"}
        t = transport if transport in valid_transports else "d"
        return self._service.show_directions(
            end=end_location, start=start_location, transport=t
        )
