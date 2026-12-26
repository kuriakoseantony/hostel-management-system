from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):

    list_display = ('username', 'get_full_name', 'role', 'email', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')

    fieldsets = DjangoUserAdmin.fieldsets + (
        ('Hostel role', {'fields': ('role', 'phone', 'hostel', 'block')}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ('Hostel role', {'fields': ('role', 'phone', 'hostel', 'block')}),
    )
