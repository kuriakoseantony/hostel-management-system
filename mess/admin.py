from django.contrib import admin

from .models import MealConfig, MealSelection


@admin.register(MealConfig)
class MealConfigAdmin(admin.ModelAdmin):
    list_display = ('meal_type', 'serving_time', 'cutoff_hours_before', 'discount_amount')


@admin.register(MealSelection)
class MealSelectionAdmin(admin.ModelAdmin):
    list_display = ('student', 'meal_config', 'meal_date', 'choice')
    list_filter = ('meal_config', 'choice', 'meal_date')
