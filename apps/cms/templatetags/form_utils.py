from django.template.loader_tags import register


@register.filter
def css_class(field, cls):
    return field.as_widget(attrs={"class": cls})


@register.filter
def custom_attrs(field, raw_attrs):
    """Format:
        attr1:val1,attr2:val2,attr3:val3
    """
    raw_attrs = raw_attrs.split(",")
    attrs = {}
    for pair in raw_attrs:
        key, val = pair.split(":")
        attrs[key] = val
    return field.as_widget(attrs=attrs)
