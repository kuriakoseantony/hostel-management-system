import uuid

from django.conf import settings
from django.db import models


class FeeBill(models.Model):

    class Status(models.TextChoices):
        UNPAID = 'unpaid', 'Unpaid'
        PENDING_VERIFICATION = 'pending_verification', 'Pending Warden Verification'
        PAID = 'paid', 'Paid'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='fee_bills',
        limit_choices_to={'role': 'student'},
    )
    billing_month = models.DateField(help_text='Always the 1st of the billed month.')
    base_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.UNPAID)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'billing_month')
        ordering = ['-billing_month']

    def __str__(self):
        return f'{self.student} - {self.billing_month.strftime("%B %Y")} (₹{self.total_amount}, {self.get_status_display()})'


class Payment(models.Model):

    bill = models.OneToOneField(FeeBill, on_delete=models.CASCADE, related_name='payment')
    receipt_no = models.CharField(max_length=20, unique=True, editable=False)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    card_last4 = models.CharField(max_length=4)
    submitted_at = models.DateTimeField(auto_now_add=True)

    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments_verified',
        limit_choices_to={'role': 'warden'},
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.receipt_no:
            self.receipt_no = f'RCPT-{uuid.uuid4().hex[:10].upper()}'
        super().save(*args, **kwargs)

    def __str__(self):
        status = 'verified' if self.verified_at else 'pending verification'
        return f'{self.receipt_no} - {self.bill.student} (₹{self.amount}, {status})'
