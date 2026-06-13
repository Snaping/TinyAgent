"""Abstract platform adapter: the OS extension point.

A :class:`PlatformAdapter` bundles one implementation per service interface for a
given operating system. Tools depend on the adapter (resolved lazily through
:func:`src.platforms.get_platform_adapter`) rather than on any concrete OS code,
so porting TinyAgent to a new OS means writing one adapter plus the service
implementations it exposes.
"""
from __future__ import annotations

import abc

from src.interfaces.calendar import ICalendarService
from src.interfaces.contacts import IContactsService
from src.interfaces.mail import IMailService
from src.interfaces.maps import IMapsService
from src.interfaces.notes import INotesService
from src.interfaces.reminders import IRemindersService
from src.interfaces.sms import ISMSService
from src.interfaces.spotlight import ISpotlightService


class PlatformAdapter(abc.ABC):
    """Provide the per-OS service implementations used by tools."""

    #: Human-readable platform identifier (e.g. ``"macos"``).
    name: str = ""

    @property
    @abc.abstractmethod
    def mail(self) -> IMailService:
        """The mail service for this platform."""

    @property
    @abc.abstractmethod
    def calendar(self) -> ICalendarService:
        """The calendar service for this platform."""

    @property
    @abc.abstractmethod
    def contacts(self) -> IContactsService:
        """The contacts service for this platform."""

    @property
    @abc.abstractmethod
    def notes(self) -> INotesService:
        """The notes service for this platform."""

    @property
    @abc.abstractmethod
    def reminders(self) -> IRemindersService:
        """The reminders service for this platform."""

    @property
    @abc.abstractmethod
    def sms(self) -> ISMSService:
        """The SMS service for this platform."""

    @property
    @abc.abstractmethod
    def maps(self) -> IMapsService:
        """The maps service for this platform."""

    @property
    @abc.abstractmethod
    def spotlight(self) -> ISpotlightService:
        """The file-search / spotlight service for this platform."""
