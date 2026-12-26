from django.urls import path

from . import views

app_name = 'mess'

urlpatterns = [
    path('meal-choice/', views.meal_choice_grid, name='meal_choice_grid'),
    path('headcount-today/', views.headcount_today, name='headcount_today'),
    path('meal-configs/', views.manage_meal_configs, name='manage_meal_configs'),
    path('meal-configs/<int:config_id>/edit/', views.edit_meal_config, name='edit_meal_config'),
]
