from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils.translation import ugettext_lazy as _
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.mixins import ListModelMixin, DestroyModelMixin

from common import swagger
from apps.users import serializers, models, factories, services
from apps.cms.views import CMSViewSet


class CMSUserViewSet(ListModelMixin, DestroyModelMixin, CMSViewSet):
    serializer_class = serializers.CMSUserSerializer
    queryset = models.User.objects.all()
    http_method_names = ["get", "post", "delete"]
    permission_required = ["cms.change_settings"]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        factory = factories.UserFactory()
        response = factory.create(username=request.data.get("username"), email=request.data.get("email"),
                                  password=request.data.get())
        if response.status:
            return self.success(status.HTTP_201_CREATED, instance=response.obj, serializer_class=self.serializer_class)
        return self.fail(status.HTTP_400_BAD_REQUEST, response.errors)

    @swagger_auto_schema(manual_parameters=[swagger.NumberParameter(name="id", required=True)])
    @transaction.atomic
    @action(methods=["DELETE"], detail=True, url_name="suspend")
    def suspend(self, request, *args, **kwargs):
        user = get_object_or_404(models.User, pk=kwargs.get('pk'))
        if not user.is_active and user.suspended_to:
            return self.fail(status=status.HTTP_404_NOT_FOUND, errors=[_("User is suspended already.")])

        service = services.UserActiveStatusService(user)
        response = service.suspend()
        if response.status:
            # todo if settings.SEND_SUSPENSION_EMAIL:
            return self.success(data={"message": _("User has been suspended.")}, status=status.HTTP_200_OK)
        return self.fail(status=status.HTTP_400_BAD_REQUEST, errors=response.errors)

    @swagger_auto_schema(manual_parameters=[swagger.NumberParameter(name="id", required=True)])
    @transaction.atomic
    @action(methods=["POST"], detail=True, url_name="unsuspend")
    def unsuspend(self, request, *args, **kwargs):
        user = get_object_or_404(models.User, pk=kwargs.get("pk"))
        if user.is_active and not user.suspended_to:
            return self.fail(errors={"error": _("User is active.")}, status=status.HTTP_404_NOT_FOUND)
        service = services.UserActiveStatusService(user)
        response = service.unsuspend()
        if response.status:
            # todo if settings.SEND_SUSPENSION_EMAIL:
            return self.success(data={"message": _("User has been unsuspended.")}, status=status.HTTP_200_OK)
        return self.fail(status=status.HTTP_400_BAD_REQUEST, errors=response.errors)
