from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import ugettext_lazy as _

User = get_user_model()


class AuthForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'placeholder': "Email",
            "class": "form-control",
            "tabindex": 1,
            "autofocus": True
        })
    )
    password = forms.CharField(
        required=True,
        strip=False,
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Password'),
            "class": "form-control pwstrength",
            "data-indicator": "pwindicator",
            "tabindex": 2
        }))
    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            "class": "custom-control-input",
            "tabindex": 3
        })
    )

    class Meta:
        fields = ['email', 'password', 'email']
