import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.users import forms, models


@pytest.fixture
def user(db):
    user = models.User.objects.create_user_with_random_password(username="test", email="test@test.com")
    return user


@pytest.fixture
def image(tmpdir):
    path = tmpdir.mkdir("files").join("image.jpg")
    path.write_binary(("x11" * 100).encode())
    upload_file = open(str(path), 'rb')
    return SimpleUploadedFile(upload_file.name, upload_file.read())


def test_set_password_form():
    form = forms.SetPasswordForm()
    assert "password" in form.fields
    assert "confirm_password" in form.fields
    assert form.fields["password"].required
    assert form.fields["confirm_password"].required


def test_registration_form():
    form = forms.RegistrationForm()
    assert "email" in form.fields
    assert "username" in form.fields
    assert form.fields["email"].required
    assert form.fields["username"].required


def test_change_password_form():
    form = forms.ChangePasswordForm()
    assert isinstance(form, forms.SetPasswordForm)
    assert "old_password" in form.fields
    assert form.fields["old_password"].required


def test_forgot_password_form(db):
    form = forms.ForgotPasswordForm(data={"email": "test@test.com"})
    assert "email" in form.fields
    assert form.fields["email"].required
    assert form.is_valid()
    assert form.data["email"] == "test@test.com"


def test_user_settings_form(db, image):
    settings = models.UserSettings.load()
    form = forms.UserSettingsForm(instance=settings, data={"default_avatar": image.name},
                                  files={"default_avatar": image})
    assert form.is_valid()
    settings = form.save()
    assert getattr(settings, "default_avatar")


def test_user_settings_form_cleaning_data(db, image):
    form = forms.UserSettingsForm(data={"default_avatar": image.name, "clear_default_avatar": True},
                                  files={"default_avatar": image})
    assert form.is_valid()
    settings = form.save()
    with pytest.raises(ValueError) as e:
        assert not settings.default_avatar.file


def test_profile_form():
    profile_data = {"first_name": "test", "last_name": "test", "description": "test", "phone_number": 123456789}
    form = forms.ProfileForm(data=profile_data)
    assert form.is_valid()
    assert form.data == profile_data
    for field_name, value in profile_data.items():
        assert form.data[field_name] == value
