from django.urls import path
from .views import cms_views, api_views

app_name = "dan_auth"

cms_patterns = [
    path("login/", cms_views.LoginView.as_view(), name="login"),
    path("logout/", cms_views.LogoutView.as_view(), name="logout"),
]

api_patterns = [
    # oauth2
    path("api/token/", api_views.TokenView.as_view(), name="token"),
    path("api/revoke_token/", api_views.RevokeTokenView.as_view(), name="revoke-token"),
    path("api/refresh_token/", api_views.RefreshTokenView.as_view(), name="refresh-token"),
]


urlpatterns = cms_patterns + api_patterns

