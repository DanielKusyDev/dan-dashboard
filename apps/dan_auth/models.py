from django.conf import settings
from django.db import models

from apps.cms.models import SingletonModel


class AuthSettings(SingletonModel):
    login_redirect_page = models.URLField(default=settings.LOGIN_REDIRECT_URL)
