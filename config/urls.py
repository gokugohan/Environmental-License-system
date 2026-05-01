from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns

# Non-prefixed URLs
urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
]

# Prefixed URLs (English default has no prefix)
urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls', namespace='core')),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('licenses/', include('apps.licenses.urls', namespace='licenses')),
    prefix_default_language=False,
)

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Always serve media files in this environment to support Railway's ephemeral storage
if settings.MEDIA_URL:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Admin site customization
admin.site.site_header = 'Environmental License System'
admin.site.site_title = 'ELS Admin'
admin.site.index_title = 'Environmental Licensing Administration'
