from django.contrib import admin

from .models import FeeBill, Payment


@admin.register(FeeBill)
class FeeBillAdmin(admin.ModelAdmin):
    list_display = ('student', 'billing_month', 'base_amount', 'discount_amount', 'total_amount', 'status')
    list_filter = ('status', 'billing_month')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('receipt_no', 'bill', 'amount', 'card_last4', 'submitted_at', 'verified_by', 'verified_at')
    list_filter = ('verified_at',)
