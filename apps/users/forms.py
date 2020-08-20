from django import forms
from django.forms import widgets
from django.utils.translation import gettext_lazy as _

from . import models


class SetPasswordForm(forms.Form):
    password = forms.CharField(
        required=True,
        strip=False,
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Password'),
            "class": "form-control pwstrength",
            "data-indicator": "pwindicator",
        }))

    confirm_password = forms.CharField(
        required=True,
        strip=False,
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Password'),
            "class": "form-control pwstrength",
            "data-indicator": "pwindicator",
        }))


class RegistrationForm(forms.ModelForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"class": "form-control"}))
    username = forms.CharField(widget=forms.TextInput(attrs={"class": "form-control"}))

    class Meta:
        model = models.User
        fields = ["email", "username"]


class ChangePasswordForm(SetPasswordForm):
    old_password = forms.CharField(
        required=True,
        strip=False,
        widget=forms.PasswordInput(
            attrs={'placeholder': _('Old password'),
                   'class': 'form-control'}
        ))


class ForgotPasswordForm(forms.ModelForm):
    email = forms.EmailField(label=_("Email"),
                             required=True,
                             widget=forms.EmailInput(attrs={
                                 "placeholder": _("Email"),
                                 "class": "form-control",
                                 "tabindex": 1,
                                 "autofocus": True
                             }))

    class Meta:
        model = models.User
        fields = ["email"]


class UserSettingsForm(forms.ModelForm):
    default_avatar = forms.FileField(widget=forms.FileInput({"class": "custom-file-input"}), required=False)
    clear_default_avatar = forms.CharField(widget=forms.HiddenInput, required=False)

    def clean(self):
        cleaned_data = super(UserSettingsForm, self).clean()
        if cleaned_data.get("clear_default_avatar"):
            del cleaned_data["default_avatar"]
        return cleaned_data

    def save(self, **kwargs):
        if not self.cleaned_data.get('default_avatar'):
            self.instance.default_avatar = None
        return super(UserSettingsForm, self).save()

    class Meta:
        model = models.UserSettings
        fields = "__all__"


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(widget=widgets.TextInput(attrs={
        "class": "form-control"
    }), label=_("First name"), help_text=_("Please fill in the first name"))

    last_name = forms.CharField(widget=widgets.TextInput(attrs={"class": "form-control"}), label=_("Last name"),
                                help_text=_("Please fill in the last name"))

    phone_number = forms.CharField(widget=widgets.TextInput(attrs={"class": "form-control",
                                                                   "pattern": "^\+?1?\d{9,15}$"}),
                                   required=False, label=_("Phone"))
    description = forms.CharField(widget=widgets.Textarea(attrs={"class": "form-control", "style": "height: 100px"}),
                                  required=False, label=_("Bio"))

    class Meta:
        model = models.Profile
        fields = ("first_name", "last_name", "phone_number", "description")
