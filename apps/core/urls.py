from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('manual/', views.manual, name='manual'),
    path('settings/', views.settings_page, name='settings'),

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
]
