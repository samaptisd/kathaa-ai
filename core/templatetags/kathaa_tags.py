from django import template

register = template.Library()


@register.filter
def last_digit(value):
    text = str(value or "0")
    return text[-1]
