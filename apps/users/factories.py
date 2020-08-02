import abc

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from common.services import ServiceResponse
from . import models

User = get_user_model()


class BaseUserFactory(metaclass=abc.ABCMeta):

    @abc.abstractmethod
    def _create(self, data):
        raise NotImplementedError

    def create(self, data: dict) -> User:
        try:
            User(**data).full_clean()
            user = self._create(data)
            response = ServiceResponse(status=True, obj=user)
        except ValidationError as e:
            response = ServiceResponse(status=False, errors=e)
        return response


class UserFactory(BaseUserFactory):
    def _create(self, data):
        return User.objects.create_user(**data)

    def register(self, data):
        try:
            user = User.objects.create_user_with_random_password(**data)
            response = ServiceResponse(True, obj=user)
        except ValidationError as e:
            response = ServiceResponse(False, errors=e.messages)
        return response


class StaffFactory(BaseUserFactory):
    def _create(self, data):
        return User.objects.create_staff(**data)


class SuperuserFactory(BaseUserFactory):
    def _create(self, data):
        return User.objects.create_superuser(**data)


class ProfileFactory(object):
    def create(self, data):
        profile = models.Profile(**data)
        try:
            profile.full_clean()
            profile.save()
            return ServiceResponse(True, obj=profile)
        except ValidationError as e:
            return ServiceResponse(False, errors=e)
