from django.conf import settings
from django.core.exceptions import ValidationError


def _validate_file(file, size_limit):
    if file.size > size_limit:
        raise ValidationError("Max size of file is %s MB" % size_limit / 10 ** 6)


def validate_image(image):
    return _validate_file(image.file, settings.MAX_IMAGE_SIZE)


def validate_file(file):
    return _validate_file(file.file, settings.MAX_FILE_SIZE)
