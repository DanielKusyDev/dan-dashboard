from django.db import transaction
from django.utils.translation import ugettext_lazy as _
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response

from apps.cms import views
from apps.users.models import User
from common import swagger
from . import serializers, models, services


class MailViewSet(views.CMSViewSet):

    serializer_class = serializers.MailSerializer
    http_method_names = ["post"]
    queryset = models.Mail.objects.all()
    service_class = services.MailService

    @swagger_auto_schema(responses=swagger.get_string_response({
        status.HTTP_201_CREATED: {"message": _("Emails were sent successfully.")}}
    ))
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        mail_data = request.data
        html_used = mail_data.pop("html_used", False)
        content = mail_data.pop("content", {})
        service = self.service_class()
        to = mail_data.pop("to", [])
        to = list(User.objects.filter(id__in=to).values_list("email", flat=True))
        if html_used:
            service.build_template_mail(to=to, subject=content.get("subject"), template_string=content.get("body"))
        else:
            service.build_text_mail(to=to, **content)
        service.send()
        return Response(data={"message": _("Emails were sent successfully.")}, status=status.HTTP_201_CREATED)
