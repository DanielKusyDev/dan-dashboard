import abc
import functools
import typing

from django.core.exceptions import ValidationError
from django.db.models import Model
from django.utils import timezone


class ServiceError(Exception):
    pass


def single_instance_only(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        if args[0].many:
            raise ServiceError("Method not allowed with many=True")
        return fn(*args, **kwargs)

    return wrapper


class ServiceResponse(object):
    def __init__(self, status: bool, obj: object = None, message: object = None, errors=()):
        self.status = status
        self.obj = obj
        self.message = message
        if errors:
            self.errors = self.get_errors(errors)

    def get_errors(self, errors):
        if isinstance(errors, ValidationError):
            errors = errors.messages
        elif isinstance(errors, Exception):
            errors = [error for error in errors.args]
        elif isinstance(errors, str):
            errors = [errors]
        return errors

    def is_valid(self):
        return self.status

    def __bool__(self) -> bool:
        return self.is_valid()


class CommonService(abc.ABC):
    pass


class ModelService(abc.ABC):
    def __init__(self, instance, many=False):
        self.instance = instance
        self.many = many

    def _customize_instance_before_clean(self, data) -> Model:
        return self.instance

    @single_instance_only
    def update(self, data):
        for attr_name, value in data.items():
            setattr(self.instance, attr_name, value)
        self._customize_instance_before_clean(data)
        try:
            self.instance.full_clean()
        except ValidationError as e:
            return ServiceResponse(status=False, errors=e)
        else:
            self.instance.save()
        return ServiceResponse(True, obj=self.instance)

    def delete(self):
        self.instance.delete()
        return ServiceResponse(True)


class DateService(object):

    @staticmethod
    def get_this_week() -> typing.Tuple:
        now = timezone.now()
        start_week = now - timezone.timedelta(now.weekday())
        end_week = start_week + timezone.timedelta(7)
        return now, start_week, end_week
