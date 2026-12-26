from datetime import datetime, timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class MealConfig(models.Model):

    class MealType(models.TextChoices):
        BREAKFAST = 'breakfast', 'Breakfast'
        LUNCH = 'lunch', 'Lunch'
        DINNER = 'dinner', 'Dinner'

    meal_type = models.CharField(max_length=20, choices=MealType.choices, unique=True)
    serving_time = models.TimeField(help_text='When this meal is actually served.')
    cutoff_hours_before = models.PositiveIntegerField(
        default=4,
        help_text='How many hours before serving_time students must finalize their choice.',
    )
    discount_amount = models.DecimalField(
        max_digits=8, decimal_places=2,
        help_text='Credited toward the monthly bill for each meal skipped (not applied for veg choice).',
    )

    class Meta:
        ordering = ['meal_type']

    def __str__(self):
        return f'{self.get_meal_type_display()} ({self.serving_time}, cutoff {self.cutoff_hours_before}h before)'

    def cutoff_moment_for(self, meal_date):
        serving_datetime = datetime.combine(meal_date, self.serving_time)
        serving_datetime = timezone.make_aware(serving_datetime) if timezone.is_naive(serving_datetime) else serving_datetime
        return serving_datetime - timedelta(hours=self.cutoff_hours_before)

    def is_still_open_for(self, meal_date):
        return timezone.now() < self.cutoff_moment_for(meal_date)


class MealSelection(models.Model):

    class Choice(models.TextChoices):
        VEG = 'veg', 'Veg'
        SKIP = 'skip', 'Skipped'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='meal_selections',
        limit_choices_to={'role': 'student'},
    )
    meal_config = models.ForeignKey(MealConfig, on_delete=models.CASCADE, related_name='selections')
    meal_date = models.DateField()
    choice = models.CharField(max_length=10, choices=Choice.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'meal_config', 'meal_date')
        ordering = ['meal_date']

    def __str__(self):
        return f'{self.student} - {self.get_choice_display()} for {self.meal_config.get_meal_type_display()} on {self.meal_date}'
