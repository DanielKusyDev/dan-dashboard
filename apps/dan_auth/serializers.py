from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class OAuthSerializer(serializers.Serializer):
    client_id = serializers.CharField(write_only=True)
    client_secret = serializers.CharField(write_only=True)


class NewTokenSerializer(OAuthSerializer, serializers.ModelSerializer):
    grant_type = serializers.CharField(default="password")

    class Meta:
        model = User
        fields = ["username", "password", "grant_type", "client_id", "client_secret"]
        extra_kwargs = {"password": {"write_only": True}}
        ref_name = None


class RevokeTokenSerializer(OAuthSerializer):
    token = serializers.CharField()

    class Meta:
        ref_name = None


class RefreshTokenSerializer(OAuthSerializer):
    refresh_token = serializers.CharField()
    grant_type = serializers.CharField(default="refresh_token")
    access_token = serializers.CharField()
    token_type = serializers.CharField(default="bearer")

    class Meta:
        ref_name = None
