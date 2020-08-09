from django.conf import settings
from django.contrib.auth import get_user_model, logout
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import FormView

from apps.cms.views import CMSNoAuthView, CMSView
from apps.dan_auth import forms
from apps.dan_auth.services import AuthService

User = get_user_model()


class LoginView(CMSNoAuthView, FormView):
    http_method_names = ['get', 'post']
    template_name = "auth/login.html"
    success_url = settings.LOGIN_REDIRECT_URL
    form_class = forms.AuthForm

    @transaction.atomic
    def post(self, request, **kwargs):
        service = AuthService()
        response = service.authenticate(request.POST.get("email"), request.POST.get("password"))
        if response.status:
            user = response.obj
            service.authorize(request, user, request.POST.get("remember_me"))
            return redirect(self.success_url)
        return self.fail(request, status=401, errors=response.errors)


class LogoutView(CMSView):
    http_method_names = ["get", ]

    def get(self, request, **kwargs):
        logout(request)
        return redirect(reverse("dan_auth:login"))
