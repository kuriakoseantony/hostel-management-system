from django.db import migrations
from decimal import Decimal


DEFAULT_MEALS = [
    ('breakfast', '08:00', 11, Decimal('20.00')),
    ('lunch', '12:30', 4, Decimal('35.00')),
    ('dinner', '20:00', 6, Decimal('35.00')),
]


def seed_meals(apps, schema_editor):
    MealConfig = apps.get_model('mess', 'MealConfig')
    for meal_type, serving_time, cutoff_hours, discount in DEFAULT_MEALS:
        MealConfig.objects.get_or_create(
            meal_type=meal_type,
            defaults={
                'serving_time': serving_time,
                'cutoff_hours_before': cutoff_hours,
                'discount_amount': discount,
            },
        )


def remove_meals(apps, schema_editor):
    MealConfig = apps.get_model('mess', 'MealConfig')
    MealConfig.objects.filter(meal_type__in=[m[0] for m in DEFAULT_MEALS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('mess', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_meals, remove_meals),
    ]
