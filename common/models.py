from django.core.validators import RegexValidator
from django.db import models
from django.utils.translation import ugettext_lazy as _

phone_regex_validator = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message=_("Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."))


class PhoneField(models.CharField):
    description = "Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    default_validators = [phone_regex_validator]

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_length", 17)
        kwargs.setdefault("blank", True)
        kwargs.setdefault("default", "")
        super(PhoneField, self).__init__(*args, **kwargs)

