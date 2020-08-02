from __future__ import absolute_import, unicode_literals

import os

from celery import Celery
from django.conf import settings

settings_name = 'core.settings'

os.environ.setdefault('DJANGO_SETTINGS_MODULE', settings_name)
app = Celery(settings.CELERY_APP_NAME)
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

task_always_eager = False

