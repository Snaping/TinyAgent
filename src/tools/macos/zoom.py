"""Zoom meeting tool (cross-platform REST API)."""
from __future__ import annotations

import datetime
from typing import ClassVar, Optional, Sequence
from zoneinfo import ZoneInfo

import aiohttp
import dateutil.parser

from src.tools.base import BaseTool
from src.tools.registry import register_tool


class ZoomService:
    """Zoom REST API service for meeting creation."""

    _TIMEZONE = "US/Pacific"
    _MEETINGS_ENDPOINT = "https://api.zoom.us/v2/users/me/meetings"

    def __init__(self, access_token: str) -> None:
        self._access_token = access_token

    async def get_meeting_link(
        self,
        topic: str,
        start_time: str,
        duration: int,
        meeting_invitees: Sequence[str],
    ) -> str:
        start_time_utc = (
            dateutil.parser.parse(start_time)
            .replace(tzinfo=ZoneInfo(self._TIMEZONE))
            .astimezone(datetime.timezone.utc)
            .strftime("%Y-%m-%dT%H:%M:%SZ")
        )
        topic = topic[:200]

        resp = await aiohttp.ClientSession().post(
            self._MEETINGS_ENDPOINT,
            headers={
                "Authorization": f"Bearer {self._access_token}",
                "Content-Type": "application/json",
            },
            json={
                "topic": topic,
                "start_time": start_time_utc,
                "duration": duration,
                "meeting_invitees": meeting_invitees,
            },
        )
        info = await resp.json()
        return info["join_url"]


@register_tool
class GetZoomMeetingLinkTool(BaseTool):
    """Create a Zoom meeting and return the join URL.
    You need to call create_calendar_event to attach the zoom link as a note,
    or compose_new_email to send the link to invitees.
    Duration is in minutes. Start time format is 'YYYY-MM-DD HH:MM:SS'."""

    name: ClassVar[str] = "get_zoom_meeting_link"

    def __init__(
        self,
        zoom_access_token: str = "",
        zoom_service: Optional[object] = None,
        contacts_service: Optional[object] = None,
    ) -> None:
        if zoom_service:
            self._service = zoom_service
        elif zoom_access_token:
            self._service = ZoomService(zoom_access_token)
        else:
            self._service = None
        self._contacts = contacts_service

    async def _arun(
        self,
        topic: str,
        start_time: str,
        duration: int,
        meeting_invitees: list[str],
    ) -> str:
        if not self._service:
            return "Zoom access token not configured."

        from src.tiny_agent.tiny_agent_tools import ensure_email_formatting

        meeting_invitees = ensure_email_formatting(
            meeting_invitees if isinstance(meeting_invitees, list) else [meeting_invitees],
            self._contacts,
        )
        return await self._service.get_meeting_link(
            topic=topic,
            start_time=start_time,
            duration=duration,
            meeting_invitees=meeting_invitees,
        )
