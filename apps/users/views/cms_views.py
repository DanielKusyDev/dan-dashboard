from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils.translation import ugettext_lazy as _
from django.views.generic import FormView

from apps.cms.views import CMSView, CoreSettingsDetailsView, CMSNoAuthView
from apps.users import forms, models, services, factories


class UserView(CMSView):
    template_name = "users/list.html"
    http_method_names = ["get", ]

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)


class ChangePasswordView(CMSView):
    template_name = "users/change_password.html"
    extra_context = {"form": forms.ChangePasswordForm()}
    http_method_names = ["get", "post"]

    def post(self, request, *args, **kwargs):
        service = services.UserService(request.user)
        service_response = service.change_password(
            password=request.POST.get("password"),
            confirm_password=request.POST.get("confirm_password"),
            old_password=request.POST.get("old_password")
        )
        if service_response.status:
            update_session_auth_hash(request, service_response.obj)
            return self.success(request, message_list=[_("Password has been changed successfully.")])
        return self.fail(request, service_response.errors)


class ProfileView(CMSView):
    template_name = "users/details.html"
    http_method_names = ["get", "put", "post"]

    def get_context_data(self, **kwargs):
        pk = kwargs.get("pk", None)
        user = get_object_or_404(models.User, pk=pk)
        context = {
            "user": user,
            "form": forms.ProfileForm(instance=user.profile)
        }
        return context

    def post(self, request, *args, **kwargs):
        factory = factories.ProfileFactory()
        response = factory.create(request.POST)
        if response.status:
            return redirect("users:details", kwargs=response.obj.pk)
        return self.fail(request, response.errors)

    @transaction.atomic
    def put(self, request, pk=None, **kwargs):
        user = get_object_or_404(models.User, pk=pk, profile__isnull=False)
        service = services.ProfileService(instance=user)
        response = service.update(request.POST)
        if response.status:
            return self.success(request, message_list=[_("Profile has been updated.")])
        return self.fail(request, response.errors)


class RegisterView(CMSNoAuthView, FormView):
    template_name = "users/register.html"
    form_class = forms.RegistrationForm

    def post(self, request, *args, **kwargs):
        factory = factories.UserFactory()
        data = {
            "username": request.POST.get("username"),
            "email": request.POST.get("email"),
            "is_active": False,
        }
        with transaction.atomic():
            response = factory.register(**data)
            if not response.status:
                return self.fail(request, errors=response.errors)
            service = services.UserActiveStatusService(instance=response.obj)
            activation_response = service.create_activation_token()
            if not activation_response.status:
                return self.fail(request, errors=response.errors)
            response = service.create_activation_email()
        response.obj.send()
        return self.success(request, status=201, message_list=[_("Check your email for activation message.")])


class ActivateUserView(CMSNoAuthView, FormView):
    template_name = "users/activate.html"
    form_class = forms.SetPasswordForm
    http_method_names = ["get", "post"]

    def get(self, request, token=None, **kwargs):
        get_object_or_404(models.ActivationToken, token=token)
        return super().get(request, token=token, **kwargs)

    @transaction.atomic
    def post(self, request, token=None, **kwargs):
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        token_obj = get_object_or_404(models.ActivationToken, token=token)
        service = services.UserActiveStatusService(token_obj.user)
        response = service.activate(password, confirm_password)
        if response.status:
            messages.success(request, _("User has been registered."))
            return redirect(reverse("dan_auth:login"))
        return self.fail(request, errors=response.errors)


class ResetPasswordView(CMSNoAuthView, FormView):
    template_name = "auth/reset_password.html"

    form_class = forms.SetPasswordForm
    http_method_names = ["get", "post"]

    def get(self, request, token=None, **kwargs):
        get_object_or_404(models.ResetPasswordToken, token=token)
        return super().get(request, token=token, **kwargs)

    @transaction.atomic
    def post(self, request, token=None, **kwargs):
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        token_obj = get_object_or_404(models.ResetPasswordToken, token=token)
        service = services.UserService(token_obj.user)
        response = service.reset_password(password, confirm_password)
        if response.status:
            messages.success(request, _("User has been registered."))
            return redirect(reverse("dan_auth:login"))
        return self.fail(request, errors=response.errors)


class ForgotPasswordView(CMSNoAuthView, FormView):
    http_method_names = ["get", "post"]
    template_name = "auth/forgot_password.html"
    form_class = forms.ForgotPasswordForm

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        user = models.User.objects.filter(email=request.POST.get("email"))
        if user:
            service = services.ForgotPasswordService(user)
            service.create_reset_password_token()
            response = service.create_reset_password_email()
            response.obj.send()
        return self.success(request, template_name="auth/forgot_password_success.html",
                            message_list=[_("Check your email for reset password link.")])


class SettingsView(CoreSettingsDetailsView):
    model = models.UserSettings
    form_class = forms.UserSettingsForm
    template_name = "users/settings.html"
