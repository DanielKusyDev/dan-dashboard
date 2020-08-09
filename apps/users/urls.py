from django.urls import path, include
from rest_framework import routers

from .views import cms_views, cms_api_views

app_name = "users"

router = routers.DefaultRouter()
router.register("", cms_api_views.UserViewSet, basename="users")

urlpatterns = [
    path("api/", include(router.urls)),

    path("", cms_views.UserView.as_view(), name="list"),
    path("<int:pk>/profile/", cms_views.ProfileView.as_view(), name="details"),

    path("register/", cms_views.RegisterView.as_view(), name="register"),
    path("register/<slug:token>/", cms_views.ActivateUserView.as_view(), name="activate"),

    path("password/", cms_views.ChangePasswordView.as_view(), name="change_password"),
    path("password/reset/<slug:token>/", cms_views.ResetPasswordView.as_view(), name="reset_password"),
    path("password/reset", cms_views.ForgotPasswordView.as_view(), name="forgot_password"),

    path("settings/", cms_views.SettingsView.as_view(), name="settings")
]
