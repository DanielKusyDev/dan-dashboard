from django.apps import apps

from apps.cms.models import Settings


def get_setting_sections():
    sections = []
    settings = Settings.objects.all()

    for i, setting in enumerate(settings):
        app_config = apps.get_app_config(setting.app)
        if hasattr(app_config, "settings") and app_config.settings:
            settings = getattr(app_config, "settings")
            sections.append(settings)
    return sections


class CMSService(object):
    pass
