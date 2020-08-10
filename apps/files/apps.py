from django.utils.translation import ugettext_lazy as _

from apps.cms.apps import DanConfig


class FilesConfig(DanConfig):
    name = 'apps.files'
    sidebar_data = {
        "name": "Files",
        "icon_class": "fas fa-folder-open",
        "perms": ["is_staff"]
    }

    items_data = [
        {
            "name": _("Files"),
            "url_reverse": "files:files",
            "perms": ["is_staff"]
        },
        {
            "name": _("Images"),
            "url_reverse": "files:images",
            "perms": ["is_staff"]
        },
        {
            "name": _("Videos"),
            "url_reverse": "files:videos",
            "perms": ["is_staff"]
        },
    ]
