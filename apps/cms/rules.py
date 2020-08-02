import rules

rules.add_perm("cms.change_settings", rules.is_superuser)
