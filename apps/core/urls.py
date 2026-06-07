from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('manual/', views.manual, name='manual'),

    # Settings — landing redirects to sub-sections
    path('settings/', views.settings_landing, name='settings'),
    path('settings/landing/', views.settings_landing, name='settings_landing'),
    path('settings/site/', views.settings_site, name='settings_site'),
    path('settings/geography/', views.settings_geography, name='settings_geography'),
    path('settings/users/', views.settings_users, name='settings_users'),
    path('settings/licenses/', views.settings_licenses, name='settings_licenses'),
    path('settings/roles/', views.settings_roles, name='settings_roles'),

    # Roles & Permissions (RBAC) API
    path('api/role/create/', views.role_create, name='role_create'),
    path('api/role/<int:pk>/update/', views.role_update, name='role_update'),
    path('api/role/<int:pk>/delete/', views.role_delete, name='role_delete'),
    path('api/role/<int:pk>/permissions/', views.role_set_permissions, name='role_set_permissions'),
    path('api/role/<int:pk>/toggle-permission/', views.role_toggle_permission, name='role_toggle_permission'),
    path('api/role/<int:pk>/users/', views.role_assign_users, name='role_assign_users'),
    path('api/user/<int:pk>/permissions/', views.user_set_permissions, name='user_set_permissions'),

    # Geography cascade API (for form dropdowns)
    path('api/posts/', views.get_posts, name='api_posts'),
    path('api/sukus/', views.get_sukus, name='api_sukus'),

    # Municipality CRUD
    path('api/municipality/create/', views.municipality_create, name='municipality_create'),
    path('api/municipality/<int:pk>/update/', views.municipality_update, name='municipality_update'),
    path('api/municipality/<int:pk>/delete/', views.municipality_delete, name='municipality_delete'),

    # Administrative Post CRUD
    path('api/post/create/', views.post_create, name='post_create'),
    path('api/post/<int:pk>/update/', views.post_update, name='post_update'),
    path('api/post/<int:pk>/delete/', views.post_delete, name='post_delete'),

    # Suku CRUD
    path('api/suku/create/', views.suku_create, name='suku_create'),
    path('api/suku/<int:pk>/update/', views.suku_update, name='suku_update'),
    path('api/suku/<int:pk>/delete/', views.suku_delete, name='suku_delete'),

    # User Management CRUD
    path('api/user/create/', views.user_create_api, name='user_create'),
    path('api/user/<int:pk>/update/', views.user_update_api, name='user_update'),
    path('api/user/<int:pk>/delete/', views.user_delete_api, name='user_delete'),

    # License Category CRUD
    path('api/license-category/create/', views.license_category_create, name='license_category_create'),
    path('api/license-category/<int:pk>/update/', views.license_category_update, name='license_category_update'),
    path('api/license-category/<int:pk>/delete/', views.license_category_delete, name='license_category_delete'),

    # License Type CRUD
    path('api/license-type/create/', views.license_type_create, name='license_type_create'),
    path('api/license-type/<int:pk>/update/', views.license_type_update, name='license_type_update'),
    path('api/license-type/<int:pk>/delete/', views.license_type_delete, name='license_type_delete'),
]
