from django import template
import logging

logger = logging.getLogger(__name__)
register = template.Library()

@register.filter(name='split')
def split(value, delimiter=','):
    """
    Split a string by the given delimiter.
    Usage: {{ some_string|split:"," }}
    """
    if not value:
        return []
    try:
        return [item.strip() for item in str(value).split(delimiter) if item.strip()]
    except Exception as e:
        logger.error(f"Error in split filter: {e}")
        return []
