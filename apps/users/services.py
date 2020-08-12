from datetime import timedelta
from typing import Union, List

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db.models import QuerySet
from django.urls import reverse
from django.utils.timezone import now
from django.utils.translation import ugettext_lazy as _

from apps.mails.models import TemplateSettings
from apps.mails.services import MailService
from common.services import ServiceResponse, single_instance_only, ModelService
from . import models, mixins

User = get_user_model()


class UserService(mixins.TokenServiceMixin, ModelService):

    @single_instance_only
    def set_password(self, password: str, confirm_password: str):
        try:
            self._validate_passwords(password, confirm_password)
        except ValidationError as e:
            return ServiceResponse(False, errors=e.messages)
        else:
            self.instance.set_password(password)
            self.instance.save()
            return ServiceResponse(True, self.instance)

    def _validate_passwords(self, password: str, confirm_password: str):
        if password != confirm_password:
            raise ValidationError(_("The two password fields did not match"))
        validate_password(password)

    def _validate_old_password(self, password: str):
        if not self.instance.check_password(password):
            raise ValidationError(_("Password does not match."))

    @single_instance_only
    def change_password(self, password: str, confirm_password: str, old_password: str):
        try:
            self._validate_old_password(old_password)
            if old_password == password:
                raise ValidationError({"password": ["New password must differ from the old one."]})
        except ValidationError as e:
            return ServiceResponse(False, errors=e.messages)
        else:
            return self.set_password(password, confirm_password)

    @single_instance_only
    def reset_password(self, password: str, confirm_password: str):
        try:
            self.validate_token(self.instance.resetpasswordtoken)
            self._validate_passwords(password, confirm_password)
        except ValidationError as e:
            return ServiceResponse(False, errors=e.messages)
        else:
            self.instance.set_password(password)
            self.instance.resetpasswordtoken.delete()
            self.instance.save()

            return ServiceResponse(True, obj=self.instance)

    def _customize_instance_before_clean(self, data):
        if password := data.get("password"):
            self.instance.set_password(password)


class UserActiveStatusService(mixins.TokenServiceMixin, ModelService):

    @single_instance_only
    def send_activation_email(self, activation_token):
        template_path = TemplateSettings.load().account_activation
        context = {
            "username": self.instance.username,
            "url": settings.BASE_URL + reverse("users:activate", kwargs={"token": activation_token.token})
        }
        subject = _("Welcome to Dan CMS!")
        mail_service = MailService()
        mail_service.build_template_mail(to=self.instance.email, subject=subject,
                                         template_path=template_path, context=context)
        mail_service.send()

    @single_instance_only
    def create_activation_token(self):
        if self.instance.is_active:
            return ServiceResponse(False, errors=[_("Given User is active already.")])
        activation_token, created = models.ActivationToken.objects.get_or_create(user=self.instance)
        activation_token.generated_at = now()
        activation_token.save()
        return ServiceResponse(True, obj=activation_token)

    @single_instance_only
    def activate(self, password: str, confirm_password: str):
        try:
            self.validate_token(self.instance.activationtoken)
        except ValidationError as e:
            return ServiceResponse(False, errors=e.messages)
        else:
            user_service = UserService(self.instance.activationtoken.user)
            set_password_response = user_service.set_password(password, confirm_password)
            update_response = user_service.update({"is_active": True})
            if set_password_response.status and update_response.status:
                self.instance = user_service.instance
                self.instance.activationtoken.delete()
                return ServiceResponse(True, obj=self.instance)
            return ServiceResponse(False, errors=[*set_password_response.errors, *update_response.errors])

    @single_instance_only
    def suspend(self, period=settings.DEFAULT_SUSPENSION_PERIOD):
        user_service = UserService(self.instance)
        return user_service.update({"suspended_to": now() + timedelta(**period), "is_active": False})

    @single_instance_only
    def unsuspend(self):
        user_service = UserService(self.instance)
        return user_service.update({"is_active": False, "suspended_to": None})


class ForgotPasswordService(ModelService):

    @single_instance_only
    def create_reset_password_token(self):
        token, created = models.ResetPasswordToken.objects.get_or_create(user=self.instance)
        token.generated_at = now()
        token.save()
        return ServiceResponse(True, obj=token)

    @single_instance_only
    def send_email_with_token(self):
        template_path = "mails/defaults/reset_password.html"
        context = {
            "url": settings.BASE_URL + reverse("users:reset_password",
                                               kwargs={"token": self.instance.resetpasswordtoken.token})
        }
        subject = _("Reset Password.")
        mail_service = MailService()
        mail_service.build_template_mail(self.instance.email, subject, template_path=template_path, context=context)
        mail_service.send()


class GroupService(object):

    def _normalize_users(self, users):
        return [users] if isinstance(users, User) else users

    def add_to_group(self, users: Union[User, List[User], QuerySet], get_or_create: bool = False, **kwargs):

        if get_or_create:
            group, create = Group.objects.get_or_create(**kwargs)
        else:
            try:
                group = Group.objects.get(**kwargs)
            except Group.DoesNotExist as e:
                return ServiceResponse(False, errors=e)

        users = self._normalize_users(users)
        group.user_set.add(*users)
        return ServiceResponse(True, obj=group)

    def remove_from_group(self, users, **kwargs):
        try:
            group = Group.objects.get(**kwargs)
        except Group.DoesNotExist as e:
            return ServiceResponse(False, errors=e)

        users = self._normalize_users(users)
        group.user_set.remove(*users)
        return ServiceResponse(True, obj=group)

    def move_from_to_group(self, src_group_name, dst_group_name, users, get_or_create=True):
        remove_response = self.remove_from_group(users, name=src_group_name)
        add_response = self.add_to_group(users, name=dst_group_name, get_or_create=get_or_create)
        if remove_response.status and add_response.status:
            return add_response

        errors = [error for error in [remove_response.errors, add_response.errors] if error is not None]
        return ServiceResponse(False, errors=errors)


class ProfileService(ModelService):
    pass
