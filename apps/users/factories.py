import abc

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError

from common.services import ServiceResponse
from . import models

User = get_user_model()


class BaseUserFactory(metaclass=abc.ABCMeta):

    @abc.abstractmethod
    def _create(self, username: str, email: str, **data):
        raise NotImplementedError

    def create(self, username: str, email: str, password: str = "", **data) -> User:
        try:
            if not password:
                password = User.objects.make_random_password()

            User(username=username, email=email, password=password, **data).full_clean()
            user = self._create(username, email, password=password, **data)
            response = ServiceResponse(status=True, obj=user)
        except ValidationError as e:
            response = ServiceResponse(status=False, errors=e)
        return response


class UserFactory(BaseUserFactory):
    def _create(self, username, email, **data):
        return User.objects.create_user(username=username, email=email, **data)

    def register(self, username: str, email: str, **data):
        try:
            user = User.objects.create_user_with_random_password(username=username, email=email, **data)
            response = ServiceResponse(True, obj=user)
        except ValidationError as e:
            response = ServiceResponse(False, errors=e.messages)
        return response


class StaffFactory(BaseUserFactory):
    def _create(self, username: str, email: str, **data):
        return User.objects.create_staff(username=username, email=email, **data)


class SuperuserFactory(BaseUserFactory):
    def _create(self, username: str, email: str, **data):
        return User.objects.create_superuser(username=username, email=email, **data)


class ProfileFactory(object):
    def create(self, data):
        profile = models.Profile(**data)
        try:
            profile.full_clean()
            profile.save()
            return ServiceResponse(True, obj=profile)
        except ValidationError as e:
            return ServiceResponse(False, errors=e)
