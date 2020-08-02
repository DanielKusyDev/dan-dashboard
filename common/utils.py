import datetime
import os
from typing import Any
from uuid import uuid4


class ImageDir(object):

    @classmethod
    def get_filename(cls, instance, filename):
        ext = filename.split(".")
        ext = ext[-1] if len(ext) > 1 else "jpeg"
        filename = f"{uuid4().hex}.{ext}"
        return filename

    @classmethod
    def get_settings_image_dir(cls, instance, filename):
        filename = cls.get_filename(instance, filename)
        directory = os.path.join("settings/", filename)
        return directory


def gen_hex(length=32):
    return uuid4().hex[:length]


class ResultDict(object):
    """
    Class describes result of service call.
    """

    def __init__(self, status: bool, obj: object = None, message: object = None):
        """
        :param status: Indicates if service call was successful or not.
        :param obj: Object to return if it has some sense. e.g. user instance in registration service
        :param message: Message to return, usually present if service was unsuccessful.
        """
        self.status = status
        self.obj = obj
        self.message = message

    def __bool__(self) -> bool:
        return self.status

    def __str__(self):
        return self.status

    def is_valid(self):
        return self.status


def methods_started_with(obj: Any, s: str):
    for field in obj.__dir__():
        if field.startswith(s):
            yield getattr(obj, field)


def time_as_dict(time: datetime):
    minutes = time.seconds // 60
    hours = minutes // 60
    weeks = time.days // 7
    time_dict = {
        'days': time.days % 7,
        'minutes': minutes % 60,
        'hours': hours % 24,
        'weeks': weeks,
        'years': time.days // 365
    }
    return time_dict

