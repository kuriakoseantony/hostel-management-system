from django.conf import settings
from django.db import models


class Notification(models.Model):

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    message = models.CharField(max_length=255)
    link = models.CharField(
        max_length=255,
        blank=True,
        help_text='Optional relative URL the notification should link to when clicked.',
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        status = 'read' if self.is_read else 'unread'
        return f'{self.recipient} - {self.message[:40]} ({status})'
