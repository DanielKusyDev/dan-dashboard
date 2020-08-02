from django import template
from django.contrib.auth.models import Group

register = template.Library()


@register.filter
def check_permissions(user, args):
    rules = args.split(',')
    for rule_string in rules:
        if not user.has_perm(rule_string):
            return False
    return True


@register.filter
def check_permissions_any(user, args):
    rules = args.split(',')
    for rule_string in rules:
        if user.has_perm(rule_string):
            return True
    return False


@register.simple_tag
def has_group(user, group_name):
    return Group.objects.filter(name=group_name, user=user).exists()


@register.filter
def has_any_group(user, group_names):
    names = group_names.split(",")
    return Group.objects.filter(name__in=names, user=user).exists()


@register.filter
def has_all_groups(user, group_names):
    names = group_names.split(",")
    return Group.objects.filter(name__in=names, user=user).exists()
