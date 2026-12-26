from django.contrib import admin
from .models import InspectionReport

@admin.register(InspectionReport)
class InspectionReportAdmin(admin.ModelAdmin):
    list_display = ('room', 'rating', 'conducted_by', 'inspected_at')
    list_filter = ('rating',)
