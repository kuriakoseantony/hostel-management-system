from django.conf import settings
from django.db import models
from django.utils import timezone


class LeaveApplication(models.Model):

    class Status(models.TextChoices):
        PENDING_VERIFICATION = 'pending_verification', 'Pending Caretaker Verification'
        PENDING_APPROVAL = 'pending_approval', 'Pending Warden Approval'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        COMPLETED = 'completed', 'Completed'
        OVERDUE = 'overdue', 'Overdue'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leave_applications',
        limit_choices_to={'role': 'student'},
    )
    reason = models.TextField()
    from_date = models.DateField()
    to_date = models.DateField()
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.PENDING_VERIFICATION)

    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='leaves_verified',
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='leaves_approved',
    )
    approved_at = models.DateTimeField(null=True, blank=True)

    rejection_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.student} leave {self.from_date} to {self.to_date} ({self.get_status_display()})'

    @property
    def is_overdue_for_return(self):
        return self.status == self.Status.APPROVED and timezone.now().date() > self.to_date
