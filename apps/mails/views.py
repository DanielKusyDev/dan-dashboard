from apps.cms.views import CoreSettingsDetailsView
from . import models, forms


class SettingsView(CoreSettingsDetailsView):
    model = models.MailSettings
    form_class = forms.MailSettingsForm
    template_name = "mails/settings.html"
