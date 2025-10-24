from django import template

register = template.Library()

@register.filter
def has_customer(user):
    return hasattr(user, "customer")

@register.filter
def range_filter(value):
    return range(value)