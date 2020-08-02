from django.db import models, OperationalError
from django.utils.translation import gettext_lazy as _

from common import utils

SINGLETON_PK = 1


class SingletonModel(models.Model):
    def delete(self, using=None, keep_parents=False):
        pass

    def save(self, *args, **kwargs):
        self.__class__.objects.exclude(id=self.id).delete()
        self.pk = SINGLETON_PK
        super(SingletonModel, self).save(*args, **kwargs)

    @classmethod
    def load(cls):
        try:
            obj, created = cls.objects.get_or_create(pk=SINGLETON_PK)
        except OperationalError:
            raise OperationalError("You have unapplied migrations.")
        return obj

    class Meta:
        abstract = True


class Settings(models.Model):
    ordering = models.PositiveIntegerField(verbose_name="ordering", default=0)
    app = models.CharField(verbose_name="app", max_length=1024)

    class Meta:
        ordering = ["-ordering"]


class CMSSettings(SingletonModel):
    title = models.CharField(max_length=65, default="CMS", verbose_name=_("Site title"))
    aside_title = models.CharField(max_length=65, default="CMS", verbose_name=_("Aside title"))
    logo = models.ImageField(verbose_name=_("Logo"),
                             help_text=_('The image must have a maximum size of 1MB'),
                             upload_to=utils.ImageDir.get_settings_image_dir, null=True, blank=True)
    contact_email = models.EmailField(verbose_name=_("Contact email"), null=True, blank=True)
    contact_pane_img = models.ImageField(verbose_name=_("Logo"), upload_to=utils.ImageDir.get_settings_image_dir,
                                         null=True, blank=True)
