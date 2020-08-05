from collections import namedtuple
from datetime import datetime, timedelta

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils.timezone import get_current_timezone, now

from apps.users import models

User = get_user_model()
UserData = namedtuple("UserData", ["username", "email", "password"])


@pytest.fixture
def user_data(db):
    data = UserData("test", "test@example.com", "test123!@#")
    return data


@pytest.fixture
def user(db):
    _user = User(email="john@doe.com", username="john", password="test123!@#")
    _user.save()
    return _user


@pytest.mark.parametrize("email, username, password, result", [
    ("john@doe.com", "john", "test123!@#", True),
    ("john@doe.com", "", "test123!@#", False),
    ("", "john", "test123!@#", False),
    ("john@doe.com", "john", "", False),
    ("john@doe.com", "john with spaces", "test123!@#", False),
])
def test_creation(db, email, username, password, result):
    if result:
        assert User.objects.create(email=email, username=username, password=password)
    else:
        with pytest.raises(ValidationError):
            User.objects.create(email=email, username=username, password=password)


def test_date_joined(freezer):
    _user = User()
    assert _user.date_joined.time() == datetime.now().time()


def test_string_representation(user):
    assert user.username == str(user)


def test_status(user):
    assert user.is_active
    assert not user.is_staff
    assert not user.is_superuser
    assert not user.suspended_to


@pytest.mark.parametrize("move_to, last_login, message", [
    ("2020-07-01 12:12", "2020-07-01 12:12", "moment"),
    ("2020-07-01 12:12", "2020-07-01 12:11", "1m"),
    ("2020-07-01 12:12", "2020-07-01 11:13", "59m"),
    ("2020-07-01 12:12", "2020-07-01 11:12", "1h"),
    ("2020-07-01 23:59", "2020-07-01 00:01", "23h"),
    ("2020-07-02 00:00", "2020-07-01 00:00", "1d"),
    ("2020-07-07 00:00", "2020-07-01 00:00", "6d"),
    ("2020-07-08 00:00", "2020-07-01 00:00", "01 July 2020"),
    ("2020-07-01 12:12", "2019-07-01 12:12", "01 July 2019"),
    ("2020-07-01 12:12", "2001-07-01 12:12", "01 July 2001"),
    ("2020-07-01 12:12", "2019-06-01 12:12", "01 June 2019"),
])
def test_time_since_login(freezer, user, move_to, last_login, message):
    date_format = "%Y-%m-%d %H:%M"
    freezer.move_to(datetime.strptime(move_to, date_format))
    user.last_login = datetime.strptime(last_login, date_format)
    user.last_login = datetime.replace(user.last_login, tzinfo=get_current_timezone())
    assert user.time_since_login == message


def test_never_logged_in_time_since_login(user):
    assert user.time_since_login == "-"


def test_user_raw_creation(db, user_data):
    _user = User.objects._create_user(password=user_data.password, email=user_data.email, username=user_data.username)
    assert _user
    assert _user.check_password(user_data.password)


def test_regular_user_creation(db, user_data):
    _user = User.objects.create_user(password=user_data.password, email=user_data.email, username=user_data.username)
    assert _user
    assert not _user.is_staff and not _user.is_superuser
    assert not _user.groups.exists()
    assert _user.check_password(user_data.password)


def test_staff_creation(db, user_data):
    _user = User.objects.create_staff(password=user_data.password, email=user_data.email,
                                      username=user_data.username)
    assert _user
    assert _user.is_staff and not _user.is_superuser
    assert _user.check_password(user_data.password)


def test_superuser_creation(db, user_data):
    _user = User.objects.create_superuser(password=user_data.password, email=user_data.email,
                                          username=user_data.username)
    assert _user
    assert _user.is_staff and _user.is_superuser
    assert _user.check_password(user_data.password)


def test_regular_user_with_random_password_creation(db, user_data):
    _user = User.objects.create_user_with_random_password(password=user_data.password, email=user_data.email,
                                                          username=user_data.username)
    assert _user
    assert _user.password
    assert not _user.check_password(user_data.password)


def test_staff_query(db):
    User.objects.create_staff(password=f"test123!@#", email=f"test@example.com", username=f"test")
    User.objects.create_superuser(password=f"test123!@#2", email=f"test2@example.com", username=f"test2")
    assert User.objects.staff().count() == 2


def test_superusers_query(db):
    User.objects.create_superuser(password=f"test123!@#", email=f"test@example.com", username=f"test")
    assert User.objects.staff().count() == 1
    assert User.objects.superusers().count() == 1


def test_non_staff_users_query(db, user):
    assert User.objects.non_staff().count() == 1


def test_active_and_suspended_users_only_query(db):
    User.objects.bulk_create([
        User(username="test1", email="test1@test.com", password="test123!@#", is_active=True),
        User(username="test2", email="test2@test.com", password="test123!@#", is_active=False),
    ])
    assert User.objects.active_only().count() == 1
    assert User.objects.suspended_only().count() == 1


def test_base_token_model_creation(user, freezer):
    activation_token = models.ActivationToken.objects.create(user=user)
    assert activation_token.generated_at.time() == now().time()

    reset_password_token = models.ResetPasswordToken.objects.create(user=user)
    assert reset_password_token.generated_at.time() == now().time()


@pytest.mark.parametrize("today, generated_at, is_valid", [
    ("2020-01-01 10:00", "2020-01-01 10:00", True),
    ("2020-01-01 10:01", "2020-01-01 10:00", True),
    ("2020-01-01 10:30", "2020-01-01 10:00", False),
    ("2020-01-01 09:00", "2020-01-01 10:00", False),
])
def test_if_token_is_valid(freezer, user, today, generated_at, is_valid):
    format = "%Y-%m-%d %H:%M"
    freezer.move_to(datetime.strptime(generated_at, format))
    activation_token = models.ActivationToken(user=user)
    activation_token.save()
    freezer.move_to(datetime.strptime(today, format))
    assert activation_token.is_valid() == is_valid


def test_default_activation_token_expiration(user, freezer):
    activation_token = models.ActivationToken.objects.create(user=user)
    freezer.move_to(now() + timedelta(**settings.USER_ACTIVATION_TOKEN_EXPIRATION))
    assert not activation_token.is_valid()


def test_default_reset_password_token_expiration(user, freezer):
    activation_token = models.ResetPasswordToken.objects.create(user=user)
    freezer.move_to(now() + timedelta(**settings.RESET_PASSWORD_TOKEN_EXPIRATION))
    assert not activation_token.is_valid()


def test_activation_token_length(user):
    activation_token = models.ActivationToken.objects.create(user=user)
    assert len(activation_token.token) == settings.ACTIVATION_TOKEN_LENGTH


def test_reset_password_token_length(user):
    reset_token = models.ResetPasswordToken.objects.create(user=user)
    assert len(reset_token.token) == settings.ACTIVATION_TOKEN_LENGTH
