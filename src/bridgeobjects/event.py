"""The Event class for the bridgeobjects package."""
import hashlib

from datetime import datetime, date, time

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .board import Board

__all__ = ['Event']


class Event(object):
    """
    The event object for the bridgeobjects module.

    An event is the collection of boards played as a competition,
    match or drive.

    Parameters
    ----------
    name: (str) the event's name
    date_time: (datetime.datetime) event's date and time
    """
    def __init__(
            self, name: str = "", event_date: datetime | None = None):
        if event_date and not isinstance(event_date, datetime):
            raise TypeError(f'{event_date} is not a datetime')

        self._name = name

        if not event_date:
            event_date = datetime.now()
        self._date = date(event_date.year, event_date.month, event_date.day)
        self._time = time(event_date.hour, event_date.minute)

        self._id = hashlib.sha1(str(event_date).encode()).hexdigest()[:6]
        self._site = ""
        self._session = ""
        self._scoring_method = ""

        self.boards: list["Board"] = []
        self.session = ''

    def __repr__(self):
        return f"Event('{self._name}')"

    def __str__(self) -> str:
        event_date = self._date.strftime('%d %b %Y')
        # return f'Event. Description: {self._name}, date: {event_date}.'
        return self._name

    @property
    def id(self) -> str:
        """Return the event's uuid as a string."""
        return self._id

    @property
    def name(self) -> str:
        """Return the event's name as a string."""
        return self._name

    @name.setter
    def name(self, value: str):
        """Set the name property to an allowed value."""
        self._name = value

    @property
    def site(self) -> str:
        """Return the event's site as a string."""
        return self._site

    @site.setter
    def site(self, value: str):
        """Set the site property to an allowed value."""
        self._site = value

    @property
    def scoring_method(self) -> str:
        """Return the event's scoring_method as a string."""
        return self._scoring_method

    @scoring_method.setter
    def scoring_method(self, value: str):
        """Set the session scoring_method to an allowed value."""
        self._scoring_method = value

    @property
    def date(self) -> datetime.date:
        """Return the event's date as a datetime.date."""
        return self._date

    @date.setter
    def date(self, value: datetime.date):
        """Set the date property to an allowed value."""
        assert isinstance(value, date), 'value is not a date'
        self._date = value

    @property
    def time(self) -> datetime.time:
        """Return the event's time as a datetime.time."""
        return self._time
