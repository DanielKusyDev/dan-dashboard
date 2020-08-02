from django.apps import apps
from django.conf import settings
from django.template import Context

from .models import CMSSettings, Settings
from apps.users.models import UserSettings


def get_image_url(cms_settings, field_name):
    cms_settings = CMSSettings.load()
    try:
        image = getattr(cms_settings, field_name)
        file = image.file
        image = image.url
    except ValueError:
        image = field_name.title()
    return image


def get_sidebar_elements(request):

    sidebar_elements_list = []
    sidebar_settings = Settings.objects.all()
    for setting in sidebar_settings:
        app_config = apps.get_app_config(setting.app)
        if hasattr(app_config, "sidebar") and app_config.sidebar:
            sidebar = getattr(app_config, "sidebar")
            context = Context({"user": getattr(request, "user")})
            sidebar_source = sidebar.content.render(context)
            if request.resolver_match.app_name == setting.app:
                sidebar_source = sidebar_source.replace("is_active", "active")
            sidebar_elements_list.append(sidebar_source)

    return sidebar_elements_list


def cms(request, *args, **kwargs):
    cms_settings = CMSSettings.load()
    context = {
        "settings": cms_settings,
        "user_settings": UserSettings.load(),
        "aside_elements": get_sidebar_elements(request),
        "logo": get_image_url(cms_settings, "logo"),
    }
    return context
