from django.urls import path, include
from oauth2_provider import views as oauth2_views
from . import views

app_name = "dan_auth"

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),

    # oauth2
    path('oauth2/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    path('authorize/', oauth2_views.AuthorizationView.as_view(), name="authorize"),
    path('token/', oauth2_views.TokenView.as_view(), name="token"),
    path('revoke-token/', oauth2_views.RevokeTokenView.as_view(), name="revoke-token"),
]


