from django import template
from django.urls import translate_url as dj_translate_url

register = template.Library()

@register.simple_tag(takes_context=True)
def translate_url(context, lang_code):
    """
    Expose django.urls.translate_url to templates.
    Takes current path from request and returns it translated to lang_code.
    """
    request = context.get('request')
    if not request:
        return ''
    return dj_translate_url(request.path, lang_code)
