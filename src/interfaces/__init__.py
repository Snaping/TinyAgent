"""Service interfaces for platform-agnostic tool implementations."""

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
