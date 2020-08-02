from django.urls import path, include
from rest_framework import routers

from . import views, rest_views

app_name = "users"

router = routers.DefaultRouter()
router.register("", rest_views.UserViewSet, basename="users")

urlpatterns = [
    path("api/", include(router.urls)),

    path("", views.UserView.as_view(), name="list"),
    path("<int:pk>/profile/", views.ProfileView.as_view(), name="details"),

    path("register/", views.RegisterView.as_view(), name="register"),
    path("register/<slug:token>/", views.ActivateUserView.as_view(), name="activate"),

    path("password/", views.ChangePasswordView.as_view(), name="change_password"),
    path("password/reset/<slug:token>/", views.ResetPasswordView.as_view(), name="reset_password"),
    path("password/reset", views.ForgotPasswordView.as_view(), name="forgot_password"),

    path("settings/", views.SettingsView.as_view(), name="settings")
]
