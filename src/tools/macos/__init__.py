"""MacOS tools package.

Importing this package imports every tool module, which triggers the
``@register_tool`` decorators so the tools are available on the global registry.
``ToolRegistry.discover_and_load("src.tools.macos")`` achieves the same thing.
"""
from src.tools.macos import (
    calendar,
    contacts,
    files,
    mail,
    maps,
    notes,
    reminders,
    sms,
    zoom,
)

__all__ = [
    "calendar",
    "contacts",
    "files",
    "mail",
    "maps",
    "notes",
    "reminders",
    "sms",
    "zoom",
]
