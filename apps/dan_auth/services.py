from django.conf import settings
from django.contrib.auth import authenticate, login, get_user_model
from django.utils.translation import ugettext_lazy as _

from common.services import ServiceResponse

User = get_user_model()


class AuthService(object):

    def authenticate(self, email, password):
        if authenticate(email=email, password=password):
            user = User.objects.get(email=email)
            if user.is_active or user.is_superuser:
                return ServiceResponse(True, obj=user)
        return ServiceResponse(False, errors=[_("Login failed. Invalid username and/or password.")])

    def authorize(self, request, user, remember_me=False):
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        if remember_me:
            request.session.set_expiry(settings.SESSION_COOKIE_AGE)
        return ServiceResponse(True)
