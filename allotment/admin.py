from django.contrib import admin

from .models import RoomAllotment


@admin.register(RoomAllotment)
class RoomAllotmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'bed', 'allotted_by', 'status', 'allotted_at')
    list_filter = ('status',)
    readonly_fields = ('allotted_at',)
