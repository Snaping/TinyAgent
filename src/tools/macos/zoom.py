"""Zoom tools.

Zoom is a network/token-backed service rather than an OS service, so the
meeting client must be injected (``service=``) or provided by a subclass; the
tool does not fabricate credentials. Invitee normalization still flows through
the platform adapter's contacts service.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from src.tools.macos._helpers import MacOSTool, as_list, ensure_email_formatting
from src.tools.registry import register_tool

if TYPE_CHECKING:
    from src.platforms.base import PlatformAdapter


@register_tool
class GetZoomMeetingLinkTool(MacOSTool):
    """get_zoom_meeting_link(topic: str, start_time: str, duration: int, meeting_invitees: list[str]) -> str
     - Creates a Zoom meeting and returns the join URL.
     - 'topic', 'start_time', 'duration', and 'meeting_invitees' are required.
     - 'duration' is in minutes.
     - The format for start_time is 'YYYY-MM-DD HH:MM:SS'.
    """

    def __init__(
        self,
        adapter: "PlatformAdapter | None" = None,
        service: Any | None = None,
    ) -> None:
        super().__init__(adapter=adapter)
        self._service = service

    async def arun(
        self,
        topic: str,
        start_time: str,
        duration: int,
        meeting_invitees: list[str],
    ) -> str:
        if self._service is None:
            raise RuntimeError(
                "A Zoom service must be configured (pass service=...) to create "
                "meeting links."
            )
        adapter = self._get_adapter()
        invitees = ensure_email_formatting(as_list(meeting_invitees), adapter)
        return await self._service.get_meeting_link(
            topic=topic,
            start_time=start_time,
            duration=duration,
            meeting_invitees=invitees,
        )
