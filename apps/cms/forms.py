from django import forms
from django.utils.translation import ugettext_lazy as _

from . import models

default_text_input = forms.TextInput({"class": "form-control"})
file_input = forms.FileInput({"class": "custom-file-input"})


class CmsSettingsForm(forms.ModelForm):
    title = forms.CharField(widget=default_text_input, max_length=25, required=False)

    aside_title = forms.CharField(widget=default_text_input, max_length=25, required=False)

    contact_email = forms.EmailField(widget=forms.EmailInput(attrs={"class": "form-control"}), required=True)

    logo = forms.FileField(widget=file_input, required=False)
    clear_logo = forms.CharField(widget=forms.HiddenInput, required=False)

    contact_pane_img = forms.FileField(widget=file_input, required=False, label=_("Contact pane image"))
    clear_contact_pane_img = forms.CharField(widget=forms.HiddenInput, required=False)

    class Meta:
        model = models.CMSSettings
        fields = '__all__'

    def validate_file(self, name, size, in_mb=True):
        if in_mb:
            size *= 1000
        file = self.cleaned_data.get(name, False)
        if file:
            if file.size > size:
                raise forms.ValidationError("Image file is too large.")
        else:
            self.cleaned_data[name] = None
        return file

    def clean_logo(self):
        self.validate_file('logo', 1024 * 1024 * 4)
        return self.cleaned_data.get('logo')

    def clean(self):
        cleaned_data = super(CmsSettingsForm, self).clean()
        if cleaned_data.get("clear_logo"):
            del cleaned_data["logo"]
        if cleaned_data.get("clear_contact_pane_img"):
            del cleaned_data["contact_pane_img"]
        return cleaned_data

    def save(self, commit=True):
        if not self.cleaned_data.get('logo'):
            self.instance.logo = None

        if not self.cleaned_data.get('contact_pane_img'):
            self.instance.contact_pane_img = None

        if self.cleaned_data.get('favicon') is None:
            self.instance.favicon = None

        return super(CmsSettingsForm, self).save()


class ContactForm(forms.Form):
    name = forms.CharField(max_length=1024, label=_("Name"), widget=forms.TextInput(attrs={
        "class": "form-control",
        "autofocus": "",
        "placeholder": _("Name")
    }))

    email = forms.EmailField(max_length=1024, label=_("Email"), widget=forms.EmailInput(attrs={
        "class": "form-control",
        "placeholder": _("Email")
    }))

    message = forms.CharField(label=_("Message"), widget=forms.Textarea(attrs={
        "class": "form-control",
        "placeholder": _("Type your message"),
        "data-height": "150"
    }))
