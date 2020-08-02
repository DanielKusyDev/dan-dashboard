from django.db import models


def remove_many_to_many_on_delete(instance, sender, **kwargs):
    for field in sender._meta.get_fields():
        if isinstance(field, models.ManyToManyField):
            manager = getattr(instance, field.get_attname())
            if manager.count() == 1:
                manager.all().delete()


def remove_files(instance, sender, **kwargs):
    for field_name in vars(instance):
        field = getattr(instance, field_name)
        if hasattr(field, "file"):
            field.storage.delete(field.path)
