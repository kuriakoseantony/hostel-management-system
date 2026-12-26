from django.conf import settings
from django.db import models
from django.utils import timezone


class Notice(models.Model):

    title = models.CharField(max_length=150)
    content = models.TextField()
    posted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='notices_posted')
    hostel = models.ForeignKey(
        'hostels.Hostel', on_delete=models.CASCADE, related_name='notices',
        null=True, blank=True, help_text='Leave blank to show to all hostels.',
    )
    posted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-posted_at']

    def __str__(self):
        return self.title

    @property
    def is_active(self):
        return self.expires_at is None or self.expires_at > timezone.now()
