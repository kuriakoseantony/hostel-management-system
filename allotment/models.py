from django.conf import settings
from django.db import models


class RoomAllotment(models.Model):

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        ENDED = 'ended', 'Ended'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='allotments',
        limit_choices_to={'role': 'student'},
    )
    bed = models.ForeignKey('hostels.Bed', on_delete=models.CASCADE, related_name='allotments')
    allotted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='allotments_made',
        limit_choices_to={'role': 'warden'},
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    allotted_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-allotted_at']

    def __str__(self):
        return f'{self.student} -> {self.bed} ({self.status})'
