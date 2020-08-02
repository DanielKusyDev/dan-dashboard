from django import template
from django.urls import reverse

register = template.Library()


@register.simple_tag
def active_submenu(request, pattern):
    if request == "":
        return ""
    path = request.path
    return "active" if pattern == path.split("/")[1] else ""


@register.simple_tag
def highlight_submenu_li(request, lookups):
    lookup_list = lookups.split(",")
    for lookup in lookup_list:
        url = reverse(lookup)
        if request.path == url:
            return "active"
    return ""
