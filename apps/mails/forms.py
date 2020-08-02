from django import forms
from django.utils.translation import ugettext_lazy as _

from . import models
from common import crypto

default_text_input = forms.TextInput({"class": "form-control"})


class MailSettingsForm(forms.ModelForm):
    email_host = forms.CharField(widget=default_text_input, max_length=1024, required=False)
    email_host_user = forms.CharField(widget=default_text_input, max_length=1024, required=False)
    sender_name = forms.CharField(widget=default_text_input, max_length=1024, required=False)
    email_host_password = forms.CharField(max_length=1024, strip=False,
                                          widget=forms.PasswordInput(attrs={
                                              'placeholder': '**********',
                                              "class": "form-control",
                                          }),
                                          label=_('Password'), required=False)

    def clean_email_host_password(self):
        password = self.cleaned_data.pop("email_host_password", '')
        if password != '':
            password = crypto.encrypt(password)
        else:
            password = models.MailSettings.load().email_host_password
        return password

    class Meta:
        fields = "__all__"
        model = models.MailSettings
