from rest_framework import serializers

from . import models


class CMSUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.User
        fields = ["id", "username", "email", "password", "suspended_to", "is_active"]
        read_only_fields = ["id", "username", "email", "suspended_to", "is_active"]
        extra_kwargs = {
            "password": {"write_only": True}
        }
