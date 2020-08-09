from django.contrib.auth import get_user_model
from django.http import QueryDict
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from drf_yasg.utils import swagger_auto_schema
from oauth2_provider import views
from rest_framework.views import APIView

from apps.dan_auth import serializers

User = get_user_model()


@method_decorator(name='post', decorator=swagger_auto_schema(request_body=serializers.NewTokenSerializer))
class TokenView(views.TokenView, APIView):
    def post(self, request, *args, **kwargs):
        user = get_object_or_404(User, username=request.POST["username"])
        post_data = dict(request.POST)
        post_data["username"] = [user.email]
        new_post_query = "&".join([f"{key}={val[0]}" for key, val in post_data.items()])
        new_post_query = QueryDict(new_post_query)
        request.POST = new_post_query
        return super().post(request, *args, **kwargs)


@method_decorator(name='post', decorator=swagger_auto_schema(request_body=serializers.RevokeTokenSerializer))
class RevokeTokenView(views.RevokeTokenView, APIView):
    pass


@method_decorator(name='post', decorator=swagger_auto_schema(request_body=serializers.RefreshTokenSerializer))
class RefreshTokenView(views.RevokeTokenView, APIView):
    pass
