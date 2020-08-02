from email.mime.image import MIMEImage
from typing import Union

from django.conf import settings
from django.core import mail
from django.core.mail import get_connection
from django.db import models
from django.db.models import signals
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.cms.models import CMSSettings
from apps.cms.models import SingletonModel
from common.signals import remove_many_to_many_on_delete
from common import crypto


def encrypt_password():
    return crypto.encrypt(settings.EMAIL_HOST_PASSWORD)


class MailSettings(SingletonModel):
    email_host = models.CharField(verbose_name=_("Host"), max_length=1024, default=settings.EMAIL_HOST)
    email_host_user = models.CharField(verbose_name=_("Sender"), max_length=1024, default=settings.EMAIL_HOST_USER)
    sender_name = models.CharField(verbose_name=_("Sender name"), max_length=256, default=settings.EMAIL_HOST_USER)
    email_host_password = models.CharField(_('Email host password'), max_length=1024,
                                           default=encrypt_password)


class TemplateSettings(SingletonModel):
    account_activation = models.FilePathField(verbose_name=_("account activation"),
                                              default="mails/defaults/account_activation.html")
    reset_password = models.FilePathField(verbose_name=_("reset password"),
                                          default="mails/defaults/reset_password.html")
    staff_promotion = models.FilePathField(verbose_name=_("reset password"),
                                           default="mails/defaults/staff_promotion.html")


class MailHeaders(models.Model):
    key = models.CharField(verbose_name=_("key"), max_length=1024)
    value = models.CharField(verbose_name=_("value"), max_length=1024)


class MailContent(models.Model):
    subject = models.CharField(verbose_name=_("subject"), max_length=1024)
    body = models.TextField(verbose_name=_("body"), blank=True)
    headers = models.ManyToManyField(verbose_name=_("headers"), to="MailHeaders")

    def get_message(self, **kwargs):
        raise NotImplemented

    email_message_class = None


class TemplateMailContent(MailContent):
    email_message_class = mail.EmailMultiAlternatives

    def get_message(self, to, from_email, attachments, bcc, reply_to):
        message = self.email_message_class(subject=self.subject, from_email=from_email, to=to, bcc=bcc,
                                           reply_to=reply_to)
        message.attach_alternative(self.body, 'text/html')
        message.mixed_subtype = 'related'

        logo = CMSSettings.load().logo
        if logo and "cid:logo" in self.body:
            logo_content = logo.file.read()
            logo_img = MIMEImage(logo_content, 'svg+xml')
            logo_img.add_header('Content-ID', '<logo>')
            logo_img.add_header('Content-Disposition', 'inline', filename="logo")
            message.attach(logo_img)
        if attachments:
            for attachment in attachments:
                message.attach(attachment)
        return message

    class Meta:
        proxy = True


class TextMailContent(MailContent):
    email_message_class = mail.EmailMessage

    def get_message(self, to, from_email, bcc=None, reply_to=None, **kwargs):
        message = self.email_message_class(subject=self.subject, body=self.body, from_email=from_email, to=to, bcc=bcc,
                                           reply_to=reply_to)
        return message

    class Meta:
        proxy = True


class EmailAddress(models.Model):
    address = models.EmailField(verbose_name=_("email address"), max_length=255, unique=True)
    user = models.OneToOneField(verbose_name=_("user"), to="users.User", on_delete=models.SET_NULL, null=True,
                                blank=True)

    def save(self, force_insert=False, force_update=False, using=None,
             update_fields=None):
        self.clean_fields()
        super(EmailAddress, self).save(force_insert=False, force_update=False, using=None,
                                       update_fields=None)


class Mail(models.Model):
    content = models.ForeignKey(to="MailContent", on_delete=models.SET_NULL, null=True, related_name="mails")
    from_address = models.EmailField(verbose_name=_("sender"), blank=True, null=True)
    to = models.ManyToManyField(verbose_name=_("recipient"), to="EmailAddress", related_name="emails")
    bcc = models.ManyToManyField(verbose_name=_("bcc"), to="EmailAddress", related_name="bcc_emails")
    reply_to = models.ManyToManyField(verbose_name=_("reply to"), to="EmailAddress", related_name="reply_to_emails")
    sent_at = models.DateTimeField(verbose_name=_("sent_at"), null=True)
    created_at = models.DateTimeField(verbose_name=_("created_at"), auto_now_add=True)

    def _add_address(self, address: Union[str, EmailAddress], field_name: str):
        if not isinstance(address, EmailAddress):
            address, _ = EmailAddress.objects.get_or_create(address=address)
        getattr(self, field_name).add(address)

    def add_bcc(self, address: Union[str, EmailAddress]):
        self._add_address(address, "bcc")

    def add_reply_to(self, address: Union[str, EmailAddress]):
        self._add_address(address, "reply_to")

    def add_recipient(self, address: Union[str, EmailAddress]) -> None:
        self._add_address(address, "to")

    def _get_address(self, field_name: str) -> list:
        field = getattr(self, field_name)
        if not field:
            raise ValueError(f"Field {field_name} does not exist.")
        return list(field.all().values_list("address", flat=True))

    def send(self, attachments=None) -> None:
        mail_settings = MailSettings.load()

        with get_connection(host=mail_settings.email_host, port=settings.EMAIL_PORT,
                            username=mail_settings.email_host_user,
                            password=crypto.decrypt(mail_settings.email_host_password),
                            use_tls=True) as connection:
            connection.open()
            to = self._get_address("to")
            bcc = self._get_address("bcc")
            reply_to = self._get_address("reply_to")
            from_name = f"{MailSettings.load().sender_name} <{self.from_address}>"
            message = self.content.get_message(from_email=from_name, to=to, attachments=attachments, bcc=bcc,
                                               reply_to=reply_to)
            connection.send_messages([message])
            self.sent_at = timezone.now()
            self.save()


signals.pre_delete.connect(remove_many_to_many_on_delete, sender=Mail)
signals.pre_delete.connect(remove_many_to_many_on_delete, sender=MailContent)
