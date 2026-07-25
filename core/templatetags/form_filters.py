from django import template
from django.forms import CheckboxInput, RadioSelect

register = template.Library()

@register.filter(name='add_class')
def add_class(field, css):
    """
    Add CSS class(es) to a form field.
    Usage: {{ field|add_class:"class1 class2" }}
    """
    attrs = field.field.widget.attrs
    if 'class' in attrs:
        attrs['class'] = f"{attrs['class']} {css}"
    else:
        attrs['class'] = css
    
    # Add additional attributes based on field type
    if isinstance(field.field.widget, (CheckboxInput, RadioSelect)):
        attrs['class'] = f"{attrs.get('class', '')} form-checkbox h-4 w-4 text-indigo-600 transition duration-150 ease-in-out"
    
    return field
