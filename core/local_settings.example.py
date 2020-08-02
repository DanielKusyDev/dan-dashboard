import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', '.settings')

# General
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEBUG = True
ALLOWED_HOSTS = ["*"]
SECRET_KEY = ''

# Email
EMAIL_HOST = "smtp.sendgrid.net"
EMAIL_HOST_USER = 'apikey'
EMAIL_HOST_PASSWORD = ''

# Databases
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': 'postgres',
        'USER': 'root',
        'PASSWORD': 'pass',
        'HOST': 'db',
        'PORT': '5432',
    }
}

# Celery
CELERY_BROKER_URL = 'amqp://guest:guest@rabbit:5672/'

BASE_URL = "http://127.0.0.1:8000"
INTERNAL_IPS = [
    '127.0.0.1',
]
