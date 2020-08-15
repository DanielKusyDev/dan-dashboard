from django.conf import settings
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin, Group
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models
from django.utils import timezone
from django.utils.timezone import now
from django.utils.translation import gettext_lazy as _

from apps.cms.models import SingletonModel
from apps.users.utils import TimeSinceLogin
from common import utils
from common.models import PhoneField


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, username, email, password=None, **kwargs):
        kwargs.update({"username": username, "email": email})
        user = self.model(**kwargs)
        user.set_password(password)
        user.save(using=self._db)
        self._assign_profile(user, {})
        return user

    def _assign_profile(self, user, data: dict):
        data.setdefault("user", user)
        profile = Profile(**data)
        profile.full_clean()
        profile.save()

    def create_user(self, username, email, password=None, **kwargs):
        kwargs.setdefault('is_staff', False)
        kwargs.setdefault('is_superuser', False)
        return self._create_user(username=username, email=email, password=password, **kwargs)

    def create_staff(self, username, email, password=None, **kwargs):
        kwargs.setdefault('is_staff', True)
        kwargs.setdefault('is_superuser', False)
        user = self._create_user(username=username, email=email, password=password, **kwargs)
        return user

    def create_superuser(self, username, email, password=None, **kwargs):
        kwargs.setdefault('is_staff', True)
        kwargs.setdefault('is_superuser', True)
        superuser = self._create_user(username=username, email=email, password=password, **kwargs)
        return superuser

    def create_user_with_random_password(self, username, email, **kwargs):
        kwargs.setdefault('is_staff', False)
        kwargs.setdefault('is_superuser', False)
        if "password" in kwargs.keys():
            del kwargs["password"]
        password = self.make_random_password()
        self.model(username=username, email=email, password=password, **kwargs).full_clean()
        return self._create_user(username=username, email=email, password=password, **kwargs)

    def staff(self):
        return self.filter(is_staff=True)

    def superusers(self):
        return self.filter(is_superuser=True)

    def non_staff(self):
        return self.exclude(is_staff=True).exclude(is_superuser=True)

    def active_only(self):
        return self.filter(is_active=True)

    def suspended_only(self):
        return self.filter(is_active=False)


class User(AbstractBaseUser, PermissionsMixin):
    username = models.CharField(
        _('username'),
        max_length=150,
        unique=True,
        help_text=_('Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'),
        validators=[UnicodeUsernameValidator()],
        error_messages={
            'unique': _("A user with that username already exists."),
        },
    )
    email = models.EmailField(
        _('email address'),
        unique=True,
        error_messages={
            'unique': _("A user with that email already exists."),
        },
    )
    is_staff = models.BooleanField(
        _('staff status'),
        default=False,
        help_text=_('Designates whether the user can log into this admin site.'),
    )
    is_active = models.BooleanField(
        _('active'),
        default=True,
        help_text=_(
            'Designates whether this user should be treated as active. '
            'Unselect this instead of deleting accounts.'
        ),
    )
    suspended_to = models.DateTimeField(verbose_name=_("suspended to"), null=True, blank=True)
    date_joined = models.DateTimeField(_('date joined'), default=timezone.now)
    objects = UserManager()
    EMAIL_FIELD = 'email'
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', ]

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ["id"]

    def __str__(self) -> str:
        return str(self.username)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def time_since_login(self):
        if self.last_login is None:
            return "-"
        else:
            time = utils.time_as_dict(timezone.now() - self.last_login)
            return TimeSinceLogin(self.last_login, time).get_last_login()


class Profile(models.Model):
    """ User's profile containing all extra data such us avatar or phone number"""
    user = models.OneToOneField(to=User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(verbose_name=_("avatar"), upload_to=utils.ImageDir.get_filename, blank=True, null=True)
    first_name = models.CharField(max_length=1024, blank=True, verbose_name=_("first name"), default="")
    last_name = models.CharField(max_length=1024, blank=True, verbose_name=_("last name"), default="")
    description = models.TextField(verbose_name=_("description"), blank=True, default="")
    phone_number = PhoneField()


class BaseToken(models.Model):
    generated_at = models.DateTimeField(auto_now_add=True)
    token = models.CharField()

    ttl = None

    def is_valid(self):
        if timezone.now() < self.generated_at:
            return False
        return self.generated_at > timezone.now() - timezone.timedelta(**self.ttl)

    def __str__(self) -> str:
        return str(self.token)

    def save(self, **kwargs):
        self.generated_at = now()
        return super(BaseToken, self).save(**kwargs)

    class Meta:
        abstract = True


class ActivationToken(BaseToken):
    user = models.OneToOneField(to=User, verbose_name=_('Activation token'), on_delete=models.CASCADE)
    token = models.CharField(max_length=settings.ACTIVATION_TOKEN_LENGTH, unique=True, default=utils.gen_hex)

    ttl = settings.USER_ACTIVATION_TOKEN_EXPIRATION


class ResetPasswordToken(BaseToken):
    user = models.OneToOneField(to=User, verbose_name=_('Reset password token'), on_delete=models.CASCADE)
    token = models.CharField(max_length=settings.RESET_PASSWORD_TOKEN_LENGTH)

    def save(self, *args, **kwargs):
        self.token = utils.gen_hex(settings.RESET_PASSWORD_TOKEN_LENGTH)
        return super().save(*args, **kwargs)

    ttl = settings.RESET_PASSWORD_TOKEN_EXPIRATION


class UserSettings(SingletonModel):
    default_avatar = models.ImageField(upload_to=utils.ImageDir.get_filename, null=True, blank=True,
                                       verbose_name=_("default avatar"))
