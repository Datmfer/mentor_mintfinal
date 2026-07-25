from django import template

register = template.Library()

@register.filter
def filter_status(queryset, status):
    if status == 'all':
        return queryset
    return queryset.filter(status=status)
