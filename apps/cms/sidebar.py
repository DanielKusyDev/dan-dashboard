import abc
from typing import Union, List

from django.template import Template
from django.urls import reverse


class SidebarPanel(abc.ABC):
    def __init__(self, *, name=None, url_reverse=None, class_names: Union[List[str], str] = None,
                 icon_class: str = None, perms=("allow_any",)):
        if name is None:
            raise ValueError(f"{name} is required.")
        self.name = name
        self.url = reverse(url_reverse) if url_reverse is not None else ""
        if isinstance(class_names, list):
            class_names = " ".join(class_names)
        elif class_names is None:
            class_names = ""
        self.class_names = class_names

        if icon_class is not None:
            self.icon = f'<i class="{icon_class}"></i>'
        else:
            self.icon = ""

        self.perms = perms

        self.content = None
        self.is_active = False
        self.items = []

    @abc.abstractmethod
    def create_content(self, *args, **kwargs):
        pass

    def get_perms_content(self, perms):
        perms_content = ""
        for perm in perms:
            perms_content += f'{{% has_perm "{perm}" user as {perm.replace(".", "_")}_perm %}}'
        return perms_content

    def get_perm_conditions(self, perms):
        clean_perms = [f"{perm}_perm".replace(".", "_") for perm in perms]
        return " and ".join(clean_perms)


class DropdownSidebarElement(SidebarPanel):

    def create_content(self):
        perms_content = self.get_perms_content(self.perms)
        perm_conditions_string = self.get_perm_conditions(self.perms)

        items = " ".join([item for item in self.items])

        content = f"""
        {{% load rules %}}
        {perms_content}
         {{% if {perm_conditions_string} %}}
        <li class="nav-item dropdown {self.class_names} is_active">
            <a href="{self.url}" class="nav-link has-dropdown">
                {self.icon}
                <span>{self.name}</span>
            </a>
            <ul class="dropdown-menu">
                {items}
            </ul>
        </li>
        {{% endif %}}
        """.replace("\n", "")
        self.content = Template(template_string=content)

    def add_item(self, *, url_reverse=None, name=None, perms=("allow_any",)):
        if name is None:
            raise ValueError(f"name is required.")
        url = reverse(url_reverse)
        perms_content = self.get_perms_content(perms)
        perm_conditions_string = self.get_perm_conditions(perms)

        item = f"""
            {perms_content}
            {{% if {perm_conditions_string} %}}
            <li><a href="{url}">{name}</a></li>
            {{% endif %}}
        """.replace("\n", "")
        self.items.append(item)


class SidebarElement(SidebarPanel):
    def create_content(self):
        perms_content = self.get_perms_content(self.perms)
        perm_conditions_string = self.get_perm_conditions(self.perms)

        content = f"""
        {{% load rules %}}
        {perms_content}
        {{% if {perm_conditions_string} %}}
        <li class="{self.class_names} is_active">
            <a class="nav-link" href="{self.url}">
                {self.icon}
                <span>{self.name}</span>
            </a>
        </li>
        {{% endif %}}
        """.replace("\n", "")
        self.content = Template(template_string=content)
