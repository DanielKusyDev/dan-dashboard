import hashlib

from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import ugettext_lazy as _

from common import signals
from . import validators
from .utils import upload_to

User = get_user_model()


class BaseFileManager(models.Manager):

    @staticmethod
    def _update_size(kwargs):
        file = kwargs.get("file", None)
        if file is not None:
            kwargs["size"] = file.size
        return kwargs

    def update(self, **kwargs):
        kwargs = self._update_size(kwargs)
        super().update(**kwargs)

    def create(self, **kwargs):
        kwargs = self._update_size(kwargs)
        super().create(**kwargs)


class BaseFileModel(models.Model):
    file = models.FileField(verbose_name=_("image"), upload_to=upload_to)
    sha1 = models.CharField(_('sha1'), max_length=40, blank=True, default='')
    name = models.CharField(verbose_name=_("name"), max_length=140, blank=True)
    user = models.ForeignKey(
        to=User,
        related_name='%(class)ss',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('user'),
    )
    size = models.PositiveIntegerField(verbose_name=_("size"))
    uploaded_at = models.DateTimeField(verbose_name=_('uploaded at'), auto_now_add=True)

    objects = BaseFileManager()

    def save(self, **kwargs):
        self.size = self.file.size
        return super().save(**kwargs)

    def generate_sha1(self):
        sha = hashlib.sha1()
        self.file.open()
        self.file.seek(0)
        while True:
            buf = self.file.read(104857600)
            if not buf:
                break
            sha.update(buf)
        self.sha1 = sha.hexdigest()
        self.file.seek(0)

    class Meta:
        abstract = True
        verbose_name = _('file')
        verbose_name_plural = _('files')


class File(BaseFileModel):
    file = models.FileField(verbose_name=_("image"), upload_to=upload_to, validators=[validators.validate_file])


class Image(BaseFileModel):
    file = models.ImageField(verbose_name=_("image"), upload_to=upload_to, validators=[validators.validate_image])

    class Meta(object):
        verbose_name = _('image')
        verbose_name_plural = _('images')


class Video(BaseFileModel):
    file = models.FileField(
        verbose_name=_("video"),
        upload_to=upload_to,
        blank=True,
        validators=[validators.validate_file]
    )
    thumbnail = models.ImageField(
        verbose_name=_("thumbnail"),
        upload_to=upload_to,
        blank=True,
        validators=[validators.validate_image]
    )

    class Meta(object):
        verbose_name = _('video')
        verbose_name_plural = _('videos')


models.signals.post_delete.connect(signals.remove_files, sender=Image)
models.signals.post_delete.connect(signals.remove_files, sender=File)
models.signals.post_delete.connect(signals.remove_files, sender=Video)
