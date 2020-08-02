from apps.cms.apps import DanConfig


class MailsConfig(DanConfig):
    name = 'apps.mails'

    settings_data = {
        "name": "Emails",
        "url_reverse": "mails:settings",
        "description": "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut"
                       "labore et dolore magna aliqua.",
        "icon": "fas fa-envelope",
        "perms": ["superuser_perms"]
    }
