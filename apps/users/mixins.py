from django.core.exceptions import ValidationError

from django.utils.translation import ugettext_lazy as _


class TokenServiceMixin:
    def validate_token(self, token):
        if not token.is_valid():
            raise ValidationError(_("Token has expired."))
