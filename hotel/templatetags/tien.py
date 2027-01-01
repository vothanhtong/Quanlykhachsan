from django import template

register = template.Library()


@register.filter
def vnd(so):
    """1030000 -> 1.030.000"""
    try:
        return f"{int(so or 0):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "0"

