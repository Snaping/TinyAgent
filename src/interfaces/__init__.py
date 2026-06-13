"""Service interfaces that platform adapters implement (interface isolation).

Tools depend on these abstract services rather than on any concrete OS
implementation, so a new platform only needs to provide implementations of the
interfaces it supports.
"""
from src.interfaces.calendar import ICalendarService
from src.interfaces.contacts import IContactsService
from src.interfaces.mail import IMailService
from src.interfaces.maps import IMapsService
from src.interfaces.notes import INotesService
from src.interfaces.reminders import IRemindersService
from src.interfaces.sms import ISMSService
from src.interfaces.spotlight import ISpotlightService

__all__ = [
    "ICalendarService",
    "IContactsService",
    "IMailService",
    "IMapsService",
    "INotesService",
    "IRemindersService",
    "ISMSService",
    "ISpotlightService",
]
