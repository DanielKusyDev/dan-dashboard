from django.template import Template, Context
from django.urls import reverse


class SettingSection(object):
    def __init__(self, url_reverse, name, description="", icon=None, perms=(), right_col=False):
        self.url_reverse = url_reverse
        self.name = name
        self.description = description
        self.icon = icon
        self.content = None
        self.perms = perms if not isinstance(perms, str) else [perms]
        self.right_col = right_col

    def get_perms_content(self):
        perms_content = ""
        for perm in self.perms:
            perms_content += f'{{% has_perm "{perm}" user as {perm.replace(".", "_")}_perm %}}'
        return perms_content

    def get_perm_conditions(self):
        clean_perms = [f"{perm}_perm".replace(".", "_") for perm in self.perms]
        return " and ".join(clean_perms)

    def create_content(self):
        perms_content = self.get_perms_content()
        perm_conditions_string = self.get_perm_conditions()

        html = f"""
            {{% load rules %}}
            {perms_content}
            {{% if {perm_conditions_string} %}}
        """

        html += """<div class="col">
            <div class="card card-large-icons">
                <div class="card-icon bg-primary text-white">
                    <i class="{{ icon }}"></i>
                </div>
                <div class="card-body">
                    <h4>{{ name }}</h4>
                    <p>{{ description }}</p>
                    <a href="{{ url }}" class="card-cta">Change Setting <i
                            class="fas fa-chevron-right"></i></a>
                </div>
            </div>
        </div>
        {% endif %}"""
        self.content = Template(html)

    def render(self, **data):
        url = reverse(self.url_reverse)
        context_data = {
            "icon": self.icon,
            "name": self.name,
            "description": self.description,
            "url": url,
            **data
        }
        context = Context(context_data)
        return self.content.render(context)
