from django.conf import settings
from django.urls import path
from django.views import generic

from . import views


app_name = "cms"

urlpatterns = [
    path("contact/", views.ContactView.as_view(), name="contact"),
    path("", generic.RedirectView.as_view(url=settings.LOGIN_REDIRECT_URL), name="main_page"),
    path("settings/general", views.GeneralSettingsView.as_view(), name="general_settings"),
    path("settings/", views.CMSSettingsView.as_view(), name="settings"),

]
