from django.conf import settings
from django.db import transaction
from django.utils.translation import ugettext_lazy as _
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.mixins import ListModelMixin, DestroyModelMixin, CreateModelMixin

from apps.cms.views import CMSViewSet
from apps.files import models, serializers, factories


class AbstractFileViewSet(CMSViewSet, CreateModelMixin, ListModelMixin, DestroyModelMixin):
    factory = None
    swagger_schema = None

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        response = self.factory.create(user=request.user, file=request.FILES["file"], name=request.POST.get("name"))
        if response.status:
            data = self.serializer_class(instance=response.obj).data
            return self.success(status=status.HTTP_201_CREATED, data=data)
        return self.fail(status=status.HTTP_400_BAD_REQUEST, errors=response.errors)

    @transaction.atomic
    @action(methods=["DELETE"], detail=False, url_path="many", url_name="delete_many")
    def delete_many(self, request, *args, **kwargs):
        files = self.get_queryset().filter(pk__in=request.data)
        if files:
            files.delete()
            return self.success(status=status.HTTP_200_OK)
        return self.fail(status=status.HTTP_404_NOT_FOUND)


class FileViewSet(AbstractFileViewSet):
    model = models.File
    queryset = models.File.objects.all()
    serializer_class = serializers.FileSerializer
    perm_rules = {
        "list": ["files.view"],
        "create": ["files.create"],
        "destroy": ["files.destroy"],
    }
    factory = factories.FileFactory()


class ImageViewSet(AbstractFileViewSet):
    model = models.Image
    queryset = models.Image.objects.all()
    serializer_class = serializers.ImageSerializer
    perm_rules = {
        "list": ["images.view"],
        "create": ["images.create"],
        "destroy": ["images.destroy"],
    }
    factory = factories.ImageFactory()


class VideosViewSet(AbstractFileViewSet):
    model = models.Video
    queryset = models.Video.objects.all()
    serializer_class = serializers.VideoSerializer
    perm_rules = {
        "get": "videos.view",
        "delete": "videos.delete",
        "post": "videos.add",
    }
    factory = factories.VideoFactory()

    def create_chunked_file(self, request):
        chunks_number = int(request.data["dztotalchunkcount"])
        chunk_id = int(request.data["dzchunkindex"])
        file_size = int(request.data["dztotalfilesize"])
        file_uuid = request.data["dzuuid"]
        is_valid = self.factory.file_is_valid(file_size)
        if is_valid:
            if chunk_id == chunks_number - 1:
                response = self.factory.create_chunked(user=request.user, file_uuid=file_uuid)
                if response.status:
                    data = self.serializer_class(instance=response.obj).data
                    return self.success(status=status.HTTP_201_CREATED, data=data)
                return self.fail(status=status.HTTP_400_BAD_REQUEST, errors=response.errors)
            else:
                self.factory.process_chunk(file_uuid=file_uuid, file=request.FILES["file"])
                return self.success(status=status.HTTP_204_NO_CONTENT)
        return self.fail(status=status.HTTP_400_BAD_REQUEST,
                         errors=[_(f"Max file size is") + f" {settings.MAX_FILE_SIZE / 10 ** 6} MB"])

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        if request.data.get("dztotalchunkcount") is not None:
            return self.create_chunked_file(request)
        return super().create(request, *args, **kwargs)
