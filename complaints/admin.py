from django.contrib import admin

from .models import ComplaintCategory, Complaint, ComplaintPhoto


@admin.register(ComplaintCategory)
class ComplaintCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'sla_hours')


class ComplaintPhotoInline(admin.TabularInline):
    model = ComplaintPhoto
    extra = 0
    readonly_fields = ('uploaded_at',)


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'category', 'status', 'is_overdue', 'created_at', 'sla_deadline')
    list_filter = ('status', 'category')
    readonly_fields = ('created_at', 'sla_deadline')
    inlines = [ComplaintPhotoInline]
