from abc import ABC, abstractmethod
from typing import Any, Union

from django.db import transaction
from django.db.models import Model, ManyToManyField, FieldDoesNotExist
from django.template import Context, Template
from django.template.loader import render_to_string
from django.utils.translation import ugettext_lazy as _

from common.services import CommonService
from . import models, tasks


class AbstractProduct(ABC):
    def __init__(self):
        self._parts = {}
        self._product = None

    def add(self, part_name: str, part_value: Any) -> None:
        self._parts[part_name] = part_value

    def mount_parts(self) -> Model:
        many_to_many_fields = []
        mount_methods = []
        for part_name, part_value in self._parts.items():
            try:
                field = self._product._meta.get_field(part_name)
                mount_method = self._parts.get(f"mount_{part_name}")
                # ManyToManyField requires adding objects to relation
                if isinstance(field, ManyToManyField):
                    many_to_many_fields.append((part_name, part_value))
                elif mount_method:
                    mount_methods.append(mount_method)
                else:
                    setattr(self._product, part_name, part_value)
            except FieldDoesNotExist:
                continue

        self._product.save()
        if many_to_many_fields:
            for part_name, part_value in many_to_many_fields:
                for obj in part_value:
                    getattr(self._product, part_name).add(obj)

        for method_name in mount_methods:
            getattr(self, method_name)()

        return self._product

    @property
    def raw_product(self):
        return self._product

    @property
    def parts(self):
        return self._parts


class MailProduct(AbstractProduct):
    def __init__(self):
        super().__init__()
        self._product = models.Mail()


class TextMailContentProduct(AbstractProduct):
    def __init__(self):
        super().__init__()
        self._product = models.TextMailContent()


class TemplateMailContentProduct(AbstractProduct):
    def __init__(self):
        super(TemplateMailContentProduct, self).__init__()
        self._product = models.TemplateMailContent()


class AbstractMailBuilder(ABC):

    def __init__(self):
        self._mail_product = MailProduct()
        self.settings = models.MailSettings.load()
        self._content_product = None

    def reset(self) -> None:
        self._mail_product = AbstractProduct()
        self._content_product = AbstractProduct()

    @property
    def product(self) -> AbstractProduct:
        product = self._mail_product
        return product

    def mount(self) -> None:
        content = self._content_product.mount_parts()
        self._mail_product.add("content", content)
        self._mail_product.mount_parts()

    def create_from_address(self) -> None:
        self._mail_product.add("from_address", self.settings.email_host_user)

    def _create_address(self, address: Union[list, str], field_name: str) -> None:
        if address:
            if not isinstance(address, list):
                address = [address]
            addresses_objects = []
            for raw_address in address:
                address_instance, _ = models.EmailAddress.objects.get_or_create(address=raw_address)
                address_instance.save()
                addresses_objects.append(address_instance)
            self._mail_product.add(field_name, addresses_objects)

    def create_to_address(self, to: Union[list, str]) -> None:
        self._create_address(to, "to")

    def create_bcc_address(self, bcc: Union[list, str]) -> None:
        self._create_address(bcc, "bcc")

    def create_reply_to_address(self, reply_to: Union[list, str]) -> None:
        self._create_address(reply_to, "reply_to")

    def create_subject(self, subject: str) -> None:
        self._content_product.add("subject", subject)

    @abstractmethod
    def create_body(self, *args: Any, **kwargs: Any) -> None:
        pass

    def create_header(self, key: str, val: str, **kwargs: Any):
        headers = self._content_product.parts.get("headers", [])
        header, _ = models.MailHeaders.objects.get_or_create(key=key, value=val)
        headers.append(header)
        self._content_product.add("headers", headers)


class TextMailBuilder(AbstractMailBuilder):

    def __init__(self):
        super().__init__()
        self._content_product = TextMailContentProduct()

    def create_body(self, body, *args: Any, **kwargs: Any) -> None:
        self._content_product.add("body", body)


class TemplateMailBuilder(AbstractMailBuilder):
    def __init__(self):
        super(TemplateMailBuilder, self).__init__()
        self._content_product = TemplateMailContentProduct()

    def create_body(self, template_string: str, context: dict, template_path=None):
        by_string = template_string is not None
        by_path = template_path is not None
        assert not (by_string and by_path), _("You must provide only one source of template.")
        assert by_string or by_path, _("You must provide template string or path to template.")
        context = context if context is not None else {}
        if template_path is None:
            context = Context(context)
            template = Template(template_string=template_string)
            body = template.render(context)
        else:
            body = render_to_string(template_path, context)
        self._content_product.add("body", body)


class MailService(CommonService):

    def __init__(self) -> None:
        self._builder = None
        self.erase_after_send = False
        self.mail_instance = None
        self.attachments = None

    def get_queryset(self):
        return models.Mail.objects.all()

    def extract_mail_from_builder(self):
        assert self._builder, _("No builder in object.")
        self.mail_instance = self.builder.product

    @property
    def builder(self) -> AbstractMailBuilder:
        return self._builder

    @builder.setter
    def builder(self, builder: AbstractMailBuilder) -> None:
        self._builder = builder

    def _build_mail(self, to: Union[str, list], subject: str, bcc=None, reply_to=None):
        self.builder.create_from_address()
        self.builder.create_to_address(to)
        self.builder.create_bcc_address(bcc)
        self.builder.create_reply_to_address(reply_to)
        self.builder.create_subject(subject)

    def _finish_building(self):
        with transaction.atomic():
            self.builder.mount()
        self.mail_instance = self.builder.product

    def build_text_mail(self, to: Union[str, list], subject: str, body: str, bcc=None, reply_to=None) -> None:
        self.builder = TextMailBuilder()
        self._build_mail(to, subject, bcc, reply_to)
        self.builder.create_body(body)
        self._finish_building()

    def build_template_mail(self, to: Union[str, list], subject: str, template_string=None, template_path=None,
                            context=None, bcc=None, reply_to=None) -> None:
        """
        :param attachments: ex.[MimeImage(...), ]
        """

        self.builder = TemplateMailBuilder()
        self._build_mail(to, subject, bcc, reply_to)
        self.builder.create_body(template_string, context, template_path=template_path)
        self._finish_building()

    def send(self, attachments=None, save: bool = True):
        assert self.mail_instance, _("Mail instance is not extracted from the builder.")
        raw_mail = self.mail_instance.raw_product
        return tasks.send_mail.delay(raw_mail.pk, raw_mail.content._meta.object_name, save, attachments=attachments)
