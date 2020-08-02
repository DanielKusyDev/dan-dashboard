import pytest
from django.conf import settings
from django.contrib.auth import get_user_model

from apps.users import services

User = get_user_model()


@pytest.fixture
def user_factory(db):
    return services.UserFactory()


@pytest.fixture
def user_data():
    return {"username": "testfixture", "password": "testfixture123!@#", "email": "testfixture@example.com"}


@pytest.fixture
def user(db, user_data):
    data = {"username": "testuserfixture", "password": "testuserf!xturep@ssw0rd", "email": "testuseremail@ex.com"}
    return User(**data)


@pytest.fixture
def user_service(user):
    user.save()
    return services.UserService(user)


@pytest.mark.parametrize("username, email, expected_status", [
    ("test123", "test@test.com", True),
    ("aa", "aa", False),
    ("", "", False),
    ("testfixture", "test@test.com", False),
])
def test_base_user_factory_create(db, user_factory, username, email, expected_status, user_data):
    User.objects.create(**user_data)
    data = {"email": email, "username": username}
    response = user_factory.create(data)
    assert response.status == expected_status


def test_user_factory_create(user_factory, user_data):
    response = user_factory.create(user_data)
    assert isinstance(response.obj, User)


@pytest.mark.parametrize("is_staff, is_superuser, group_name, factory", [
    (True, False, settings.LOCAL_ADMIN_GROUP_NAME, services.LocalAdminFactory),
    (True, False, settings.REGULAR_ADMIN_GROUP_NAME, services.RegularAdminFactory),
    (True, True, settings.SUPERUSER_GROUP_NAME, services.SuperuserFactory),
])
def test_staff_factories_create(db, is_staff, is_superuser, group_name, factory):
    data = {"username": "test", "password": "test123!@#", "email": "test@test.com"}
    response = factory().create(data)
    assert response.obj.is_staff == is_staff
    assert response.obj.is_superuser == is_superuser
    assert response.obj.groups.filter(name=group_name).exists()


def test_user_service_password_set(user, user_service):
    response = user_service.set_password("test_user_service_password_set_1!")
    assert response.status
    assert response.obj == user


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
    user.save()
    user_pk = user.pk
    response = user_service.delete()
    assert response.status
    assert not User.objects.filter(id=user_pk).exists()


def test_user_registration():
    assert 1 == 2
