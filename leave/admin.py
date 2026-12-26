from django.contrib import admin

from .models import LeaveApplication


@admin.register(LeaveApplication)
class LeaveApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'from_date', 'to_date', 'status', 'verified_by', 'approved_by')
    list_filter = ('status',)
