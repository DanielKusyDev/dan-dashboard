import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.users import services, factories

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


def test_user_registration(db):
    factory = factories.UserFactory()
    response = factory.register("test123", "test123@test.com", password="pass")
    assert response.status
    assert not response.obj.check_password("pass")

    response2 = factory.register("a", "a")
    assert not response2.status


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
