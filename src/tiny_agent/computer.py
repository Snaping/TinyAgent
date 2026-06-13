"""
Computer class: aggregates platform-specific service implementations.

This class acts as a service container that holds references to all
platform-specific service implementations (calendar, contacts, mail, etc.).

Supports dependency injection: services can be provided via constructor
or auto-detected based on the current platform.
"""
from __future__ import annotations

from typing import Any, Optional


class Computer:
    """
    Service container for platform-specific tool backends.

    On MacOS, this defaults to AppleScript-based implementations.
    Services can be injected via constructor for cross-platform support.
    """

    calendar: Any
    contacts: Any
    mail: Any
    maps: Any
    notes: Any
    reminders: Any
    sms: Any
    spotlight_search: Any
    zoom: Any

    def __init__(
        self,
        calendar: Optional[Any] = None,
        contacts: Optional[Any] = None,
        mail: Optional[Any] = None,
        maps: Optional[Any] = None,
        notes: Optional[Any] = None,
        reminders: Optional[Any] = None,
        sms: Optional[Any] = None,
        spotlight_search: Optional[Any] = None,
        zoom: Optional[Any] = None,
    ) -> None:
        """
        Initialize the Computer with platform-specific services.

        If no services are provided, defaults to MacOS implementations.
        """
        if calendar is None:
            from src.tools.macos.calendar import MacOSCalendarService
            calendar = MacOSCalendarService()

        if contacts is None:
            from src.tools.macos.contacts import MacOSContactsService
            contacts = MacOSContactsService()

        if mail is None:
            from src.tools.macos.mail import MacOSMailService
            mail = MacOSMailService()

        if maps is None:
            from src.tools.macos.maps import MacOSMapsService
            maps = MacOSMapsService()

        if notes is None:
            from src.tools.macos.notes import MacOSNotesService
            notes = MacOSNotesService()

        if reminders is None:
            from src.tools.macos.reminders import MacOSRemindersService
            reminders = MacOSRemindersService()

        if sms is None:
            from src.tools.macos.sms import MacOSSMSService
            sms = MacOSSMSService()

        if spotlight_search is None:
            from src.tools.macos.spotlight import MacOSSpotlightService
            spotlight_search = MacOSSpotlightService()

        self.calendar = calendar
        self.contacts = contacts
        self.mail = mail
        self.maps = maps
        self.notes = notes
        self.reminders = reminders
        self.sms = sms
        self.spotlight_search = spotlight_search
        self.zoom = zoom
