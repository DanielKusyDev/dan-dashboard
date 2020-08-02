from django.urls import path, include
from rest_framework import routers

from . import rest_views, views

app_name = "mails"

router = routers.DefaultRouter()
router.register("mails", rest_views.MailViewSet, "mails")

urlpatterns = [
    path("api/", include(router.urls)),
    path("settings/", views.SettingsView.as_view(), name="settings")
]
