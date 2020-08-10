import abc
import os
from io import BytesIO
from uuid import uuid4

from PIL import Image
from cv2 import cv2
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files import File
from django.core.files.base import ContentFile

from apps.files import models
from common.services import ServiceResponse


class AbstractFileFactory(metaclass=abc.ABCMeta):
    model: models.BaseFileModel = None
    max_size = None

    def create(self, user, file, **kwargs) -> ServiceResponse:
        kwargs.setdefault("size", file.size)
        obj = self.model(user=user, file=file, **kwargs)
        obj.generate_sha1()
        try:
            obj.full_clean()
        except ValidationError as e:
            return ServiceResponse(status=False, errors=e.messages)
        else:
            obj.save()
            return ServiceResponse(status=True, obj=obj)


class FileFactory(AbstractFileFactory):
    model = models.File


class ImageFactory(AbstractFileFactory):
    model = models.Image


class VideoFactory(AbstractFileFactory):
    model = models.Video

    def __init__(self):
        super().__init__()
        self.chunks_path = os.path.join(settings.MEDIA_ROOT, getattr(settings, "CHUNKS_PATH", "chunks"))
        if not os.path.exists(self.chunks_path):
            os.mkdir(self.chunks_path)

    @staticmethod
    def file_is_valid(file_size):
        return file_size is not None and file_size < settings.MAX_FILE_SIZE

    def process_chunk(self, file_uuid, file):
        ext = file.name.split(".")[-1]
        filename = os.path.join(self.chunks_path, f'{file_uuid}.{ext}')
        with open(filename, "ab") as dst_file:
            dst_file.write(file.file.read())
        return ServiceResponse(status=True)

    def create_chunked(self, user, file_uuid, **kwargs):
        filename = os.path.join(self.chunks_path, f'{file_uuid}.mp4')
        with open(filename, "rb") as f:
            file = File(f)
        response = self.create(user=user, file=file, **kwargs)
        try:
            os.remove(filename)
        except FileNotFoundError:
            pass
        return response

    def create(self, user, file, **kwargs):
        response = super().create(user, file, **kwargs)
        if response.status:
            return self.create_thumbnail(response.obj)
        return response

    def create_thumbnail(self, video: models.Video):
        video_file = video.file.storage.open(video.file.name)
        capture = cv2.VideoCapture(video_file.name)
        capture.set(1, 15)
        success, image = capture.read()
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        if success:
            filename = f"thumbnails/{uuid4().hex}.jpeg"
            buffer = BytesIO()
            image = Image.fromarray(image)
            image.save(buffer, format="JPEG")
            image = ContentFile(buffer.getvalue(), name=filename)
            video.thumbnail = image
            video.save()
            return ServiceResponse(status=True, obj=video)
        return ServiceResponse(False, errors=["Thumbnail creation exception"])