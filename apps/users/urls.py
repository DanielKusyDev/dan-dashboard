from django.urls import path, include
from rest_framework import routers

from .views import cms_views, cms_api_views

app_name = "users"

cms_router = routers.DefaultRouter()
cms_router.register("", cms_api_views.CMSUserViewSet, basename="users")

register_patterns = [
    path("register/", cms_views.RegisterView.as_view(), name="register"),
    path("register/<slug:token>/", cms_views.ActivateUserView.as_view(), name="activate"),
]

password_patterns = [
    path("password/", cms_views.ChangePasswordView.as_view(), name="change_password"),
    path("password/reset/<slug:token>/", cms_views.ResetPasswordView.as_view(), name="reset_password"),
    path("password/reset", cms_views.ForgotPasswordView.as_view(), name="forgot_password"),
]

urlpatterns = [
    path("api/cms/", include((cms_router.urls, "apps.users"), namespace="cms_api")),
    path("", cms_views.UserView.as_view(), name="list"),
    path("<int:pk>/profile/", cms_views.ProfileView.as_view(), name="details"),
    path("settings/", cms_views.SettingsView.as_view(), name="settings"),
    *register_patterns,
    *password_patterns
]
