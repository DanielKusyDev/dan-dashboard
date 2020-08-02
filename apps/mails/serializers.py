from rest_framework import serializers

from . import models


class MailContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.MailContent
        exclude = ("id", "headers")


class MailSerializer(serializers.ModelSerializer):
    content = MailContentSerializer()
    html_used = serializers.BooleanField(default=False)

    class Meta:
        model = models.Mail
        fields = ("to", "bcc", "content", "html_used")
