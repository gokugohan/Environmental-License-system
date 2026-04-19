from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'user_type', 'is_active']
    list_filter = ['user_type', 'is_active', 'municipality', 'administrative_post', 'suku']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'organization']
    fieldsets = BaseUserAdmin.fieldsets + (
        (_('ELS Profile'), {
            'fields': ('user_type', 'phone', 'organization', 'national_id', 'municipality', 'administrative_post', 'suku', 'address', 'profile_picture'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (_('ELS Profile'), {
            'fields': ('email', 'user_type', 'phone', 'organization'),
        }),
    )
