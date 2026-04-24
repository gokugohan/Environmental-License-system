from django.urls import resolve, Resolver404
from django.core.cache import cache
from .models import SiteSettings

def site_settings(request):
    """
    Inject SiteSettings into template context, but strictly exclude all admin-related
    views to prevent 'super' object context clashes in certain Python/Django environments.
    """
    # 1. Quick path check
    path = request.path_info.lstrip('/')
    if path.startswith('admin/') or '/admin/' in request.path:
        return {}
        
    # 2. Robust resolver check
    try:
        match = resolve(request.path_info)
        if match and match.app_name == 'admin':
            return {}
        if match and 'admin' in match.namespaces:
            return {}
    except Resolver404:
        pass

    # 3. Final safety check on request.path for i18n
    for prefix in ['/en/admin/', '/pt/admin/', '/tet/admin/']:
        if request.path.startswith(prefix):
            return {}

    from django.urls import translate_url
    translated_links = {
        'en': translate_url(request.path, 'en'),
        'pt': translate_url(request.path, 'pt'),
        'tet': translate_url(request.path, 'tet'),
    }

    settings_obj = cache.get('site_settings')
    if settings_obj is None:
        settings_obj = SiteSettings.get()
        cache.set('site_settings', settings_obj, timeout=300)

    return {
        'site_settings': settings_obj,
        'translated_links': translated_links,
    }
