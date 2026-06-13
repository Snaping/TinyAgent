"""
Shim layer: bridge between the new ToolRegistry system and the old LLMCompiler pipeline.

This module provides:
1. Helper functions for data formatting (email, phone, file paths)
2. A get_tiny_agent_tools() function that uses ToolRegistry to produce
   LangChain Tool objects for the LLMCompiler.
"""
from __future__ import annotations

import datetime
import os
import re
from typing import Any, Collection, Optional, Sequence

from src.tiny_agent.models import (
    App,
    TinyAgentToolName,
)


# ─── Helper Functions ─────────────────────────────────────────────────────────

def get_datetime(date: str | None) -> datetime.datetime | None:
    if date is None or len(date) <= 0:
        return None
    try:
        return datetime.datetime.fromisoformat(date)
    except ValueError:
        return None


def ensure_phone_number_formatting(
    phone_numbers: Sequence[str], contacts_service: Any
) -> list[str]:
    """Resolve contact names to phone numbers using the contacts service."""
    pattern = r"\d+"
    return [
        (
            phone_number
            if re.search(pattern, phone_number) is not None
            else (
                contacts_service.get_phone_number(contact_name=phone_number)
                if contacts_service
                else phone_number
            )
        )
        for phone_number in phone_numbers
    ]


def ensure_email_formatting(
    email_addresses: Sequence[str], contacts_service: Any
) -> list[str]:
    """Resolve contact names to email addresses using the contacts service."""
    return [
        email if "@" in email else (
            contacts_service.get_email_address(email)
            if contacts_service
            else email
        )
        for email in email_addresses
    ]


def ensure_file_paths(file_paths: Sequence[str], spotlight_service: Any) -> list[str]:
    """Resolve file names to paths using the spotlight service."""
    return [
        (
            file_path
            if os.path.exists(file_path)
            else (
                spotlight_service.open(file_path)
                if spotlight_service
                else file_path
            )
        )
        for file_path in file_paths
    ]


# ─── App-to-Tool Mapping ─────────────────────────────────────────────────────

APPS_TO_TOOL_NAMES = {
    App.CALENDAR: {TinyAgentToolName.CREATE_CALENDAR_EVENT},
    App.CONTACTS: {
        TinyAgentToolName.GET_PHONE_NUMBER,
        TinyAgentToolName.GET_EMAIL_ADDRESS,
    },
    App.FILES: {
        TinyAgentToolName.OPEN_AND_GET_FILE_PATH,
        TinyAgentToolName.SUMMARIZE_PDF,
    },
    App.MAIL: {
        TinyAgentToolName.COMPOSE_NEW_EMAIL,
        TinyAgentToolName.REPLY_TO_EMAIL,
        TinyAgentToolName.FORWARD_EMAIL,
    },
    App.MAPS: {
        TinyAgentToolName.MAPS_OPEN_LOCATION,
        TinyAgentToolName.MAPS_SHOW_DIRECTIONS,
    },
    App.NOTES: {
        TinyAgentToolName.CREATE_NOTE,
        TinyAgentToolName.OPEN_NOTE,
        TinyAgentToolName.APPEND_NOTE_CONTENT,
    },
    App.REMINDERS: {TinyAgentToolName.CREATE_REMINDER},
    App.SMS: {TinyAgentToolName.SEND_SMS},
    App.ZOOM: {TinyAgentToolName.GET_ZOOM_MEETING_LINK},
}


def get_tool_names_from_apps(apps: Collection[App]) -> Collection[TinyAgentToolName]:
    tool_names = set()
    for app in apps:
        tool_names.update(APPS_TO_TOOL_NAMES[app])
    return tool_names


def get_tiny_agent_tools(
    computer: Any,
    compose_email_agent: Any,
    pdf_summarizer_agent: Any,
    notes_agent: Any,
    tool_names: Collection[TinyAgentToolName],
    zoom_access_token: str | None = None,
) -> list:
    """
    Build LangChain Tool objects for the LLMCompiler.

    This is a compatibility shim that instantiates the new @register_tool
    classes and converts them to LangChain Tool objects via to_langchain_tool().
    """
    from src.tools.macos.calendar import CreateCalendarEventTool
    from src.tools.macos.contacts import GetPhoneNumberTool, GetEmailAddressTool
    from src.tools.macos.mail import ComposeNewEmailTool, ReplyToEmailTool, ForwardEmailTool
    from src.tools.macos.maps import MapsOpenLocationTool, MapsShowDirectionsTool
    from src.tools.macos.notes import CreateNoteTool, OpenNoteTool, AppendNoteContentTool
    from src.tools.macos.reminders import CreateReminderTool
    from src.tools.macos.sms import SendSMSTool
    from src.tools.macos.spotlight import OpenAndGetFilePathTool, SummarizePDFTool
    from src.tools.macos.zoom import GetZoomMeetingLinkTool

    # Extract services from Computer (or accept them directly)
    calendar_svc = getattr(computer, "calendar", None)
    contacts_svc = getattr(computer, "contacts", None)
    mail_svc = getattr(computer, "mail", None)
    maps_svc = getattr(computer, "maps", None)
    notes_svc = getattr(computer, "notes", None)
    reminders_svc = getattr(computer, "reminders", None)
    sms_svc = getattr(computer, "sms", None)
    spotlight_svc = getattr(computer, "spotlight_search", None)

    tool_name_set = {tn.value for tn in tool_names}

    tools = []

    tool_map = {
        "create_calendar_event": lambda: CreateCalendarEventTool(calendar_service=calendar_svc),
        "get_phone_number": lambda: GetPhoneNumberTool(contacts_service=contacts_svc),
        "get_email_address": lambda: GetEmailAddressTool(contacts_service=contacts_svc),
        "compose_new_email": lambda: ComposeNewEmailTool(
            mail_service=mail_svc,
            compose_email_agent=compose_email_agent,
            contacts_service=contacts_svc,
            spotlight_service=spotlight_svc,
        ),
        "reply_to_email": lambda: ReplyToEmailTool(
            mail_service=mail_svc,
            compose_email_agent=compose_email_agent,
            contacts_service=contacts_svc,
            spotlight_service=spotlight_svc,
        ),
        "forward_email": lambda: ForwardEmailTool(
            mail_service=mail_svc,
            contacts_service=contacts_svc,
            spotlight_service=spotlight_svc,
        ),
        "maps_open_location": lambda: MapsOpenLocationTool(maps_service=maps_svc),
        "maps_show_directions": lambda: MapsShowDirectionsTool(maps_service=maps_svc),
        "create_note": lambda: CreateNoteTool(notes_service=notes_svc, notes_agent=notes_agent),
        "open_note": lambda: OpenNoteTool(notes_service=notes_svc),
        "append_note_content": lambda: AppendNoteContentTool(notes_service=notes_svc, notes_agent=notes_agent),
        "create_reminder": lambda: CreateReminderTool(reminders_service=reminders_svc),
        "send_sms": lambda: SendSMSTool(sms_service=sms_svc, contacts_service=contacts_svc),
        "open_and_get_file_path": lambda: OpenAndGetFilePathTool(spotlight_service=spotlight_svc),
        "summarize_pdf": lambda: SummarizePDFTool(
            pdf_summarizer_agent=pdf_summarizer_agent,
            spotlight_service=spotlight_svc,
        ),
        "get_zoom_meeting_link": lambda: GetZoomMeetingLinkTool(
            zoom_access_token=zoom_access_token or "",
            contacts_service=contacts_svc,
        ),
    }

    for name, factory in tool_map.items():
        if name in tool_name_set:
            try:
                instance = factory()
                tools.append(instance.to_langchain_tool())
            except Exception:
                pass

    return tools
