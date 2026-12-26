from django.contrib import admin
from .models import InventoryItem

@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'block', 'quantity', 'reorder_threshold', 'is_low_stock')
    list_filter = ('block',)
