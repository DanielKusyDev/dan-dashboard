from .local_settings import *


def show_toolbar(request):
    return DEBUG


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'rules.apps.AutodiscoverRulesConfig',
    'rest_framework',
    'rest_framework_datatables',
    'drf_yasg',
    'django_js_reverse',
    'oauth2_provider',
    "celery.contrib.testing.tasks",

    "apps.cms",
    "apps.users",
    "apps.dan_auth",
    "apps.mails",
    "apps.files",
]


# Debug Toolbar
DEBUG_TOOLBAR_CONFIG = {
    "SHOW_TOOLBAR_CALLBACK": show_toolbar,
}

if DEBUG:
    INSTALLED_APPS.append('debug_toolbar')



MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'debug_toolbar.middleware.DebugToolbarMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')]
        ,
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',

                'apps.cms.context_processors.cms',
            ],
        },
    },
]

MESSAGE_STORAGE = 'django.contrib.messages.storage.session.SessionStorage'

WSGI_APPLICATION = 'core.wsgi.application'

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
# https://docs.djangoproject.com/en/3.0/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_L10N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'static/')
STATICFILES_DIRS = [
    "apps/static",
]

# Session
SESSION_EXPIRE_AT_BROWSER_CLOSE = True

# REST
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 50,
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',
        'rest_framework_datatables.renderers.DatatablesRenderer',
    ),
    'DEFAULT_FILTER_BACKENDS': (
        'common.backends.DatatablesBackend',
    ),
    'DEFAULT_SCHEMA_CLASS': 'rest_framework.schemas.coreapi.AutoSchema',
}

# Celery
CELERY_APP_NAME = "core"
accept_content = ['json']
task_serializer = 'json'
broker_transport_options = {'visibility_timeout': 3600}

# Emails
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_USE_TLS = True
EMAIL_PORT = 587

# User
AUTH_USER_MODEL = "users.User"
USER_EMAIL_FIELD = 'email'
USER_USERNAME_FIELD = 'username'
DEFAULT_SUSPENSION_PERIOD = {
    "days": 365000
}

SEND_SUSPENSION_EMAIL = True

# Tokens
ACTIVATION_TOKEN_LENGTH = 32
RESET_PASSWORD_TOKEN_LENGTH = 32

USER_ACTIVATION_TOKEN_EXPIRATION = {
    "minutes": 15
}
RESET_PASSWORD_TOKEN_EXPIRATION = {
    "minutes": 15
}

# Auth
LOGIN_URL = "/auth/login/"
LOGIN_REDIRECT_URL = "/users/"

AUTHENTICATION_BACKENDS = (
    'rules.permissions.ObjectPermissionBackend',
    'django.contrib.auth.backends.ModelBackend',
)

# Files
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media/')
IMAGE_FORMATS = ["jpg", "jpeg", "png"]
MB_POWER_INDEX = 10 ** 6
MAX_IMAGE_SIZE = 10 * MB_POWER_INDEX
MAX_FILE_SIZE = 500 * MB_POWER_INDEX
IMAGES_DISPLAYED_ON_DASHBOARD_NUMBER = 5
