from rest_framework import serializers

from . import models


class UserListSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)

    class Meta:
        model = models.User
        fields = ["id", "username", "email", "password", "suspended_to", "is_active"]
        read_only_fields = ["id", "suspended_to", "is_active"]
        extra_kwargs = {
            "password": {"write_only": True}
        }