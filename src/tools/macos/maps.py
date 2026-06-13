"""Maps tools."""
from __future__ import annotations

from src.config.enums import TransportationOptions
from src.tools.macos._helpers import MacOSTool
from src.tools.registry import register_tool


@register_tool
class MapsOpenLocationTool(MacOSTool):
    """maps_open_location(location: str) -> str
     - Opens the specified location in Apple Maps.
     - The query can be a place name, address, or coordinates.
     - Returns the URL of the location in Apple Maps.
    """

    async def arun(self, location: str) -> str:
        return self._get_adapter().maps.open_location(location)


@register_tool
class MapsShowDirectionsTool(MacOSTool):
    """maps_show_directions(start_location: str, end_location: str, transport: str) -> str
     - Show directions from a start location to an end location in Apple Maps.
     - The transport parameter defaults to 'd' (driving), but can also be 'w' (walking) or 'r' (public transit).
     - The start location can be left empty to default to the current location of the device.
     - Returns the URL of the location and directions in Apple Maps.
    """

    async def arun(
        self, start_location: str, end_location: str, transport: str
    ) -> str:
        adapter = self._get_adapter()
        transport_value = (
            transport
            if transport in TransportationOptions._value2member_map_
            else None
        )
        return adapter.maps.show_directions(
            end=end_location,
            start=start_location or None,
            transport=transport_value,
        )
