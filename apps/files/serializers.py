from rest_framework import serializers

from . import models


class FileSerializer(serializers.ModelSerializer):
    file = serializers.ImageField(use_url=True, read_only=True)
    user = serializers.CharField(source="user.username")
    uploaded_at = serializers.DateTimeField(format="%d %b %Y", read_only=True)

    class Meta:
        model = models.File
        fields = ("id", "file", "uploaded_at", "user", "name", "size")
        read_only_fields = ("id", "uploaded_at", "user", "name", "size")


class ImageSerializer(FileSerializer):
    class Meta:
        model = models.Image
        fields = ("id", "file", "uploaded_at", "user", "name")
        read_only_fields = ("id", "uploaded_at", "user", "name")


class VideoSerializer(FileSerializer):
    thumbnail = serializers.ImageField(read_only=True)

    class Meta:
        model = models.Video
        fields = ("id", "file", "uploaded_at", "user", "thumbnail")
        read_only_fields = ("id", "uploaded_at", "user", "thumbnail")

