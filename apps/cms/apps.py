import os
from typing import Union, List

from django.apps import AppConfig
from django.utils.translation import ugettext_lazy as _

from apps.cms import sidebar, settings


class DanConfig(AppConfig):
    """
    :sidebar_data:
    {
        "name": str,
        "icon_class": str,
        "perms": List[str],
        "url_reverse": "str",
        "class_names": Union[str, List[str]]
    }
    :items_data: {
        "name": str,
        "url_reverse": str,
        "perms": List[str]
    }
    :settings_data:
    {
        "name": str: required,
        "template_path": str: required,
        "description": str,
        "icon": str
    }
    """
    sidebar_data: Union[dict, None] = None
    items_data: List[dict] = []
    settings_data: Union[dict, None] = None

    def __init__(self, app_name, app_module):
        super().__init__(app_name, app_module)
        self.sidebar = None
        self.settings = None

    def create_sidebar(self) -> sidebar.SidebarPanel:
        if self.items_data:
            _sidebar = sidebar.DropdownSidebarElement(**self.sidebar_data)
            for item in self.items_data:
                _sidebar.add_item(**item)
        else:
            _sidebar = sidebar.SidebarElement(**self.sidebar_data)
        _sidebar.create_content()
        self.sidebar = _sidebar
        return self.sidebar

    def create_settings(self):
        section = settings.SettingSection(**self.settings_data)
        section.create_content()
        self.settings = section

    def ready(self):
        from . import models
        if os.environ.get('RUN_MAIN'):
            _settings = models.Settings.objects.filter(app=self.label)
            if not _settings.exists():
                models.Settings.objects.create(app=self.label)

            if self.sidebar_data:
                self.create_sidebar()
            if self.settings_data:
                self.create_settings()

            if not self.sidebar_data and not self.settings_data:
                _settings.settings.delete()


class CmsConfig(DanConfig):
    name = 'apps.cms'

    sidebar_data = {
        "name": _("Settings"),
        "icon_class": "fas fa-cogs",
        "url_reverse": "cms:settings",
        "perms": ["is_staff"]
    }

    settings_data = {
        "name": "General",
        "url_reverse": "cms:general_settings",
        "description": "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut"
                       "labore et dolore magna aliqua.",
        "icon": "fas fa-cog",
        "perms": ["superuser_perms"]
    }
