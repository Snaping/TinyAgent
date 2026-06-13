"""Core enumerations for the TinyAgent framework.

These are defined here, independent of the legacy ``src/tiny_agent/models.py``
(which imports heavy dependencies such as ``torch``), so that the modular core
stays import-light and platform-agnostic.
"""
from __future__ import annotations

from enum import Enum


class ModelType(str, Enum):
    """Supported LLM providers."""

    OPENAI = "openai"
    AZURE = "azure"
    LOCAL = "local"


class App(str, Enum):
    """Applications that TinyAgent tools can interact with."""

    CALENDAR = "calendar"
    CONTACTS = "contacts"
    FILES = "files"
    MAIL = "mail"
    MAPS = "maps"
    NOTES = "notes"
    REMINDERS = "reminders"
    SMS = "sms"
    ZOOM = "zoom"


class AgentType(str, Enum):
    """The role an agent plays within the system."""

    MAIN = "main"
    SUB_AGENT = "sub_agent"
    EMBEDDING = "embedding"


class TransportationOptions(str, Enum):
    """Directions transport modes accepted by the maps service."""

    DRIVING = "d"
    WALKING = "w"
    PUBLIC_TRANSIT = "r"
