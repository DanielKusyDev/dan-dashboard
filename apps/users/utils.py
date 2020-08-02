import abc
import datetime

from django.utils.translation import ugettext_lazy as _


class BaseTimeSinceLogin(abc.ABC):
    keys = []
    postfix = ""
    next_handler_class = None

    def __init__(self, last_login: datetime, time: datetime):
        self.last_login = last_login
        self.time = time

    def get_message(self):
        value = self.time[self.keys[0]]
        return f"{value}{self.postfix}"

    def next(self):
        return self.next_handler_class(self.last_login, self.time).get_last_login()

    def get_last_login(self):
        if any([self.time[key] > 0 for key in self.keys]):
            return self.get_message()
        return self.next()


class MinutesSinceLogin(BaseTimeSinceLogin):
    keys = ["minutes"]
    postfix = "m"

    def next(self):
        return _("moment")


class HoursSinceLogin(BaseTimeSinceLogin):
    keys = ["hours"]
    postfix = "h"
    next_handler_class = MinutesSinceLogin


class DaysSinceLogin(BaseTimeSinceLogin):
    keys = ["days"]
    postfix = "d"
    next_handler_class = HoursSinceLogin


class TimeSinceLogin(BaseTimeSinceLogin):
    keys = ["years", "weeks"]
    next_handler_class = DaysSinceLogin

    def get_message(self):
        return self.last_login.strftime("%d %B %Y")
