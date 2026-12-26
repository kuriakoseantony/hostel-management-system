from django.contrib import admin

from .models import SecurityLog


@admin.register(SecurityLog)
class SecurityLogAdmin(admin.ModelAdmin):
    list_display = ('leave', 'out_time', 'in_time', 'is_late')
    list_filter = ('in_time',)
