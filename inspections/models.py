from django.conf import settings
from django.db import models


class InspectionReport(models.Model):

    class Rating(models.TextChoices):
        GOOD = 'good', 'Good'
        NEEDS_ATTENTION = 'needs_attention', 'Needs Attention'
        POOR = 'poor', 'Poor'

    room = models.ForeignKey('hostels.Room', on_delete=models.CASCADE, related_name='inspections')
    conducted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='inspections_conducted',
    )
    rating = models.CharField(max_length=20, choices=Rating.choices)
    findings = models.TextField(help_text='What was observed during the inspection.')
    action_needed = models.TextField(blank=True, help_text='Any follow-up action required, if any.')
    inspected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-inspected_at']

    def __str__(self):
        return f'{self.room} inspected {self.inspected_at.strftime("%d %b %Y")} - {self.get_rating_display()}'
