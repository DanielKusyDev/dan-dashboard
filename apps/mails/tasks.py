from core.celery import app


@app.task
def send_mail(mail_id, proxy_name, save, attachments=None):
    from . import models
    from django.utils import timezone

    mail_instance = models.Mail.objects.get(pk=mail_id)
    sent_at = mail_instance.sent_at
    mail_instance.content = getattr(models, proxy_name).objects.get(mails__id=mail_id)
    mail_instance.send(attachments)
    if not save:
        if sent_at is not None:
            mail_instance.sent_at = timezone.now()
            mail_instance.save()
        else:
            mail_instance.delete()
