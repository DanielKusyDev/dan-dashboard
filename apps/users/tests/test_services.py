from contextlib import nullcontext

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.mails.services import MailService
from apps.users import services, factories, mixins, models
from apps.users.models import ResetPasswordToken

User = get_user_model()


@pytest.fixture
def user_factory(db):
    return factories.UserFactory()


@pytest.fixture
def user_data():
    return {"username": "testfixture", "password": "testfixture123!@#", "email": "testfixture@example.com"}


@pytest.fixture
def user(db, user_data):
    data = {"username": "testuserfixture", "password": "testuserf!xturep@ssw0rd", "email": "testuseremail@ex.com"}
    user = User.objects.create(**data)
    return user


@pytest.fixture
def user_service(user):
    return services.UserService(user)


def test_base_user_factory():
    with pytest.raises(TypeError):
        factories.BaseUserFactory()


@pytest.mark.parametrize("username, email, expected_status", [
    ("test123", "test@test.com", True),
    ("aa", "aa", False),
    ("", "", False),
    ("testfixture", "test@test.com", True),
])
def test_user_factory_create(db, user_factory, username, email, expected_status):
    response = user_factory.create(email=email, username=username)
    assert response.status == expected_status


def test_same_user_credentials_creation(db):
    data = {"username": "test", "email": "email@com.pl", "password": "pass123!@#"}
    User.objects.create(**data)
    with pytest.raises(ValidationError):
        User.objects.create_user(**data)


@pytest.mark.parametrize("is_staff, is_superuser, factory", [
    (True, False, factories.StaffFactory),
    (False, False, factories.UserFactory),
    (True, True, factories.SuperuserFactory),
])
def test_staff_factories_create(db, is_staff, is_superuser, factory):
    password = "test123!@#"
    response = factory().create(username="test", email="test@test.com", password=password)
    assert response.status
    assert response.obj.is_staff == is_staff
    assert response.obj.is_superuser == is_superuser
    assert response.obj.check_password(password)


@pytest.mark.parametrize("password, confirm_password, expected_status", [
    ("test123!@#$%^&*", "test123!@#$%^&*", True),
    ("!@#$%^&*", "test123!@#$%^&*", False),
    ("", "", False),
    ("11", "11", False),
])
def test_user_service_password_set(user_service, password, confirm_password, expected_status):
    response = user_service.set_password(password, confirm_password)
    assert response.status == expected_status


def test_user_service_update(db, user_service):
    data = {
        "username": "newtestusername1",
        "password": "newpasswordtestuser"
    }
    response = user_service.update(data)
    assert response.status
    assert response.obj.username == data["username"]
    assert response.obj.password != data["password"]
    assert response.obj.check_password(data["password"])


def test_service_user_deletion(db, user, user_service):
    user_pk = user.pk
    response = user_service.delete()
    assert response.status
    assert not User.objects.filter(id=user_pk).exists()


@pytest.mark.parametrize("password, context", [
    ("password", pytest.raises(ValidationError)),
    ("123", pytest.raises(ValidationError)),
    ("", pytest.raises(ValidationError)),
    ("pass", pytest.raises(ValidationError)),
    ("password123!@#", nullcontext()),
    ("jSu7rD3#doo@!0ll$", nullcontext())
])
def test_service_password_validation(password, context, user):
    service = services.UserService(user)
    with context:
        service._validate_passwords(password, password)


def test_service_old_password_validation(user):
    password = "oldpassword123!@#"
    user.set_password(password)
    service = services.UserService(user)
    assert service._validate_old_password(password) is None
    with pytest.raises(ValidationError):
        service._validate_old_password("newpassword")


def test_user_registration(db):
    factory = factories.UserFactory()
    response = factory.register("test123", "test123@test.com", password="pass")
    assert response.status
    assert not response.obj.check_password("pass")

    response2 = factory.register("a", "a")
    assert not response2.status


def test_changing_password(user):
    password = "passwd123!@#"
    user.set_password(password)
    service = services.UserService(user)
    assert not service.change_password(password, password, password).status
    assert not service.change_password("wrongnewpasswd123!@#", "newpasswd123!@#", password).status
    assert service.change_password("newpasswd123!@#", "newpasswd123!@#", password).status


def test_token_service_mixin(user, freezer):
    mixin = mixins.TokenServiceMixin()
    token = ResetPasswordToken.objects.create(token="abc", user=user)
    now = timezone.now() + timezone.timedelta(**settings.RESET_PASSWORD_TOKEN_EXPIRATION)
    freezer.move_to(now)
    with pytest.raises(ValidationError):
        mixin.validate_token(token)

    now = now - timezone.timedelta(minutes=1)
    freezer.move_to(now)
    with nullcontext():
        mixin.validate_token(token)


def test_reset_password(user):
    ResetPasswordToken.objects.create(user=user, token="ddd")
    service = services.UserService(user)
    assert not service.reset_password("a", "a").status
    password = "passwd123!@#"
    response = service.reset_password(password, password)
    assert response.status
    assert isinstance(response.obj, User)
    assert response.obj.check_password(password)
    assert not ResetPasswordToken.objects.filter(token="ddd")


@pytest.mark.parametrize("data, status", [
    ({}, True),
    ({"first_name": "test"}, True),
    ({"first_name": "a" * 1025}, False),
])
def test_profile_creation(db, data, status, user):
    data["user"] = user
    factory = factories.ProfileFactory()
    response = factory.create(data)
    assert response.status == status


def test_activation_email_creation(user):
    token = models.ActivationToken.objects.create(user=user)
    service = services.UserActiveStatusService(user)
    response = service.create_activation_email()
    assert response.status
    assert isinstance(response.obj, MailService)
    assert response.obj.mail_instance
    content = response.obj.mail_instance.raw_product.content
    assert token.token in content.body


@pytest.mark.parametrize("is_active, status", [(True, False), (False, True)])
def test_activation_token_creation(user, is_active, status, freezer):
    user.is_active = is_active
    user.save()
    service = services.UserActiveStatusService(user)
    response = service.create_activation_token()
    assert response.status == status

    if response.status:
        token = models.ActivationToken.objects.filter(user=user).first()
        assert token
        assert token.generated_at == timezone.now()


def test_user_activation(user):
    user.is_active = False
    user.save()
    service = services.UserActiveStatusService(user)
    service.create_activation_token()
    passwd = "passwd123!@#"
    response = service.activate(passwd, passwd)
    assert response.status
    assert response.obj.is_active
    assert not models.ResetPasswordToken.objects.filter(user=user)
    assert response.obj.check_password(passwd)


def test_suspension(user, freezer):
    service = services.UserActiveStatusService(user)
    period = {"days": 100}
    response = service.suspend(period=period)
    assert response.status
    assert not response.obj.is_active
    assert response.obj.suspended_to.date() == (timezone.now() + timezone.timedelta(**period)).date()


def test_unsuspension(user, freezer):
    service = services.UserActiveStatusService(user)
    response = service.unsuspend()
    assert response.status
    assert response.obj.is_active
    assert not response.obj.suspended_to


def test_reset_password_token_creation(user, freezer):
    service = services.ForgotPasswordService(user)
    response = service.create_reset_password_token()
    assert response.status
    token = models.ResetPasswordToken.objects.filter(user=user).first()
    assert token
    assert token.generated_at == timezone.now()


def test_reset_password_email_creation(user):
    token = models.ResetPasswordToken.objects.create(user=user)
    service = services.ForgotPasswordService(user)
    response = service.create_reset_password_email()
    assert response.status
    assert isinstance(response.obj, MailService)
    assert response.obj.mail_instance
    content = response.obj.mail_instance.raw_product.content
    assert token.token in content.body


def test_adding_to_group(user):
    service = services.GroupService(user)
    group_name = "newgroup"
    assert not Group.objects.filter(name=group_name)
    assert not service.add_to_group(name=group_name, get_or_create=False).status
    assert service.add_to_group(name=group_name, get_or_create=True).status
    assert user.groups.filter(name=group_name)


def test_removing_from_group(user):
    group_name = "newgroup"
    g = Group.objects.create(name=group_name)
    g.user_set.add(user)
    service = services.GroupService(user)
    assert service.remove_from_group(name=group_name)
    assert not user.groups.filter(name=group_name)


def test_moving_from_group_to_another(user):
    g1_name = "group1"
    g2_name = "group2"
    groups = Group.objects.bulk_create([Group(name=g1_name), Group(name=g2_name)])
    groups[0].user_set.add(user)
    service = services.GroupService(user)
    assert service.move_from_to_group(g1_name, g2_name).status
    assert user not in groups[0].user_set.all()
    assert user in groups[1].user_set.all()
