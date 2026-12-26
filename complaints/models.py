from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone

from .validators import validate_max_5mb


class ComplaintCategory(models.Model):

    name = models.CharField(max_length=50, unique=True)
    sla_hours = models.PositiveIntegerField(
        default=48,
        help_text='Hours allowed before this category auto-escalates to the Warden.',
    )

    class Meta:
        verbose_name_plural = 'Complaint categories'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} (SLA: {self.sla_hours}h)'


class Complaint(models.Model):

    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        IN_PROGRESS = 'in_progress', 'In Progress'
        RESOLVED = 'resolved', 'Resolved'
        ESCALATED = 'escalated', 'Escalated'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='complaints',
        limit_choices_to={'role': 'student'},
    )
    category = models.ForeignKey(ComplaintCategory, on_delete=models.PROTECT, related_name='complaints')
    room = models.ForeignKey('hostels.Room', on_delete=models.SET_NULL, null=True, related_name='complaints')
    description = models.TextField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.OPEN)

    sla_deadline = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='complaints_resolved',
    )
    resolution_notes = models.TextField(blank=True)

    rating = models.PositiveSmallIntegerField(null=True, blank=True, help_text='1-5 stars')
    rating_feedback = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'#{self.id} {self.category} - {self.student} ({self.get_status_display()})'

    def save(self, *args, **kwargs):
        if not self.pk and not self.sla_deadline:
            from datetime import timedelta
            self.sla_deadline = timezone.now() + timedelta(hours=self.category.sla_hours)
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        return self.status in (self.Status.OPEN, self.Status.IN_PROGRESS) and timezone.now() > self.sla_deadline


def complaint_photo_path(instance, filename):
    return f'complaints/{instance.complaint_id}/{filename}'


class ComplaintPhoto(models.Model):

    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(
        upload_to=complaint_photo_path,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png']),
            validate_max_5mb,
        ],
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Photo for complaint #{self.complaint_id}'
