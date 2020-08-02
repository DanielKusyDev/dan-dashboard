from django.utils.translation import ugettext_lazy as _

from apps.cms.apps import DanConfig


class UsersConfig(DanConfig):
    name = 'apps.users'

    sidebar_data = {
        "name": _("Users"),
        "icon_class": "fas fa-users",
        "url_reverse": "users:list"
    }

    settings_data = {
        "name": "Users",
        "url_reverse": "users:settings",
        "description": "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut"
                       "labore et dolore magna aliqua.",
        "icon": "fas fa-users-cog",
        "perms": ["superuser_perms"]
    }
