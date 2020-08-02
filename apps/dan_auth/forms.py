from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import ugettext_lazy as _

User = get_user_model()


class AuthForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': "Email"}), label="Email")
    password = forms.CharField(max_length=128, strip=False, widget=forms.PasswordInput(
        attrs={'placeholder': _('Password')}), label=_('Password'))
    remember_me = forms.BooleanField(required=False, label=_('Remember me'))

    class Meta:
        fields = ['email', 'password', 'email']
