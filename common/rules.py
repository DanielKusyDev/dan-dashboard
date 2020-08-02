import rules
from django.conf import settings


def perms_required(perm_rules: list = None, obj=rules.predicates.NO_VALUE):
    def decorator(f):
        def wrapper(cls, *args, **kwargs):
            if perm_rules:
                user = cls.request.user
                rules_list = perm_rules if isinstance(perm_rules, list) else [perm_rules]
                has_perms = all([user.has_perm(rule_name, obj) for rule_name in rules_list])
                if not has_perms and not user.is_superuser:
                    return cls.handle_no_permission()
            return f(cls, *args, **kwargs)

        return wrapper

    return decorator
