from abc import ABCMeta

from django.contrib import messages
from django.core.exceptions import ImproperlyConfigured
from django.db import transaction
from django.shortcuts import render
from django.urls import reverse
from django.utils.translation import ugettext_lazy as _
from django.views import View
from django.views.generic import TemplateView, FormView
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rules.contrib.views import PermissionRequiredMixin as RulesPermissionRequiredMixin, LoginRequiredMixin
from rules.predicates import NO_VALUE
import abc
from apps.cms import services, models, forms
from apps.mails.services import MailService


class PermissionRequiredMixin:
    permission_required = []

    def get_dict_perms(self):
        perms = {key.lower(): val for key, val in self.permission_required.items()}
        perms = perms.get(self.request.method.lower(), ())
        return perms

    def get_permission_required(self):
        if self.permission_required is None:
            raise ImproperlyConfigured(
                '{0} is missing the permission_required attribute. Define {0}.permission_required, or override '
                '{0}.get_permission_required().'.format(self.__class__.__name__)
            )
        if isinstance(self.permission_required, str):
            perms = (self.permission_required,)
        elif isinstance(self.permission_required, dict):
            perms = self.get_dict_perms()
            if not isinstance(perms, list) and not isinstance(perms, tuple):
                perms = (perms,)
        else:
            perms = self.permission_required
        return perms


class CMSViewInterface(abc.ABC):

    @abc.abstractmethod
    def fail(self, *args, **kwargs):
        raise NotImplementedError

    @abc.abstractmethod
    def success(self, *args, **kwargs):
        raise NotImplementedError


class CMSViewSet(CMSViewInterface, PermissionRequiredMixin, GenericViewSet):
    lookup_url_kwarg = "pk"

    def get_dict_perms(self):
        if self.action:
            perms = {key.lower(): val for key, val in self.permission_required.items()}
            perms = perms.get(self.action, ())
            return perms
        return []

    def response(self, status, data=None, instance=None):
        if instance is not None and data is not None:
            raise ImproperlyConfigured("You must not provide both data and instance arguments.")
        elif not instance and not self.serializer_class:
            raise ImproperlyConfigured("To get data from instance you must provide both instance and serializer class.")
        elif instance:
            data = self.serializer_class(instance=instance).data
        return Response(data=data, status=status)

    def success(self, status=200, data=None, instance=None):
        return self.response(status, data, instance)

    def fail(self, status=400, errors=None):
        if errors is not None:
            errors = {"errors": errors}
        return self.response(status, errors)

    def check_permissions(self, request):
        perms = self.get_permission_required()
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        if lookup_url_kwarg in self.kwargs:
            obj = self.get_object()
        else:
            obj = NO_VALUE
        if not self.request.user.has_perms(perms, obj):
            self.permission_denied(request)


class CMSNoAuthView(CMSViewInterface, TemplateView):
    def fail(self, request, errors, status=400, **kwargs):
        for error in errors:
            messages.error(request, error)

        kwargs.setdefault("template_name", self.template_name)
        kwargs.setdefault("status", status)
        kwargs.setdefault("context", self.get_context_data())
        return render(request, **kwargs)

    def success(self, request, status=200, context=None, message_list=(), **kwargs):
        _context = self.get_context_data()
        if context:
            _context.update(context)
        for message in message_list:
            messages.success(request, message)

        kwargs.setdefault("template_name", self.template_name)
        kwargs.setdefault("status", status)
        kwargs.setdefault("context", _context)
        return render(request, **kwargs)


class CMSView(LoginRequiredMixin, PermissionRequiredMixin, RulesPermissionRequiredMixin, CMSNoAuthView):

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not self.has_permission():
            return self.handle_no_permission()
        return super().dispatch(request, *args, **kwargs)


class CoreSettingsDetailsView(CMSView, FormView, metaclass=ABCMeta):
    http_method_names = ["get", "post"]
    permission_required = {
        "get": "superuser"
    }
    model = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.model:
            raise ImproperlyConfigured("You must specify model for chosen form.")

    def get_context_data(self, **kwargs):
        sections = services.get_setting_sections()
        header = _("Settings")
        for section in sections:
            section.url = reverse(section.url_reverse)
            if section.url == self.request.path:
                header = section.name
        context = {
            "form": self.form_class(instance=self.model.objects.first()),
            "sections": sections,
            "header": header
        }
        return context

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        form = self.form_class(instance=self.model.objects.first(), data=request.POST, files=request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, _("Settings have been updated successfully!"))
        else:
            messages.error(request, _("Something went wrong. Try again later."))
        return render(request, self.template_name, self.get_context_data())


class CMSSettingsView(CMSView):
    template_name = "cms/settings.html"
    http_method_names = ["get"]
    permission_required = {
        "get": "cms.change_settings"
    }

    def get_context_data(self, **kwargs):
        sections = services.get_setting_sections()
        second_element = False
        settings_elements_list = []
        for setting in sections:
            content = setting.render(user=self.request.user)
            if not second_element:
                settings_elements_list.append([content])
                second_element = True
            else:
                settings_elements_list[-1].append(content)
                second_element = False
        context = super().get_context_data()
        context["sections"] = settings_elements_list
        return context


class GeneralSettingsView(CoreSettingsDetailsView):
    template_name = "cms/general.html"
    form_class = forms.CmsSettingsForm
    model = models.CMSSettings


class ContactView(CMSNoAuthView, FormView):
    template_name = "cms/contact.html"
    http_method_names = ["get", "post"]
    form_class = forms.ContactForm
    service_class = MailService

    def get_context_data(self, **kwargs):
        context = super(ContactView, self).get_context_data(**kwargs)
        context["contact_pane_img"] = models.CMSSettings.load().contact_pane_img
        return context

    def send_mail_to_staff(self, mail_service, data):
        message = data.get('message')
        name = data.get('name')
        reply_to = data.get("email")
        subject = f"[CMS]: {message[:10]}..."
        message = f"Message from {name} <{reply_to}>\n\n{message}"
        to = models.CMSSettings.load().contact_email
        mail_service.build_text_mail(to=to, subject=subject, body=message, reply_to=reply_to)
        mail_service.send()

    def send_mail_to_reporter(self, mail_service, data):
        template_path = "mails/defaults/contact_mail.html"
        subject = _("We received your report.")
        mail_service.build_template_mail(to=data.get("email"), subject=subject, template_path=template_path)
        mail_service.send()

    def post(self, request, *args, **kwargs):
        form = self.form_class(data=request.POST)
        if form.is_valid():
            mail_service = self.service_class()
            self.send_mail_to_staff(mail_service, form.data)
            self.send_mail_to_reporter(mail_service, form.data)
            messages.success(request, _("Your message was sent to our staff. We will answer as fast as possible."))
        else:
            messages.error(request, _("Something went wrong. Try again later."))
        return render(request, self.template_name, self.get_context_data())


def handler403(request, exception, template_name="cms/errors/errors-403.html"):
    response = render(request, template_name)
    response.status_code = 403
    return response


def handler404(request, exception, template_name="cms/errors/errors-404.html"):
    response = render(request, template_name)
    response.status_code = 404
    return response


def handler500(request, template_name="cms/errors/errors-500.html"):
    response = render(request, template_name)
    response.status_code = 500
    return response


def handler503(request, template_name="cms/errors/errors-503.html"):
    response = render(request, template_name)
    response.status_code = 503
    return response
