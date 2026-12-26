from django.urls import path

from . import views

app_name = 'complaints'

urlpatterns = [
    path('raise/', views.raise_complaint, name='raise_complaint'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('<int:complaint_id>/rate/', views.rate_complaint, name='rate_complaint'),
    path('caretaker-dashboard/', views.caretaker_dashboard, name='caretaker_dashboard'),
    path('<int:complaint_id>/start-progress/', views.start_progress, name='start_progress'),
    path('<int:complaint_id>/resolve/', views.resolve_complaint, name='resolve_complaint'),
    path('categories/', views.manage_categories, name='manage_categories'),
    path('categories/add/', views.add_category, name='add_category'),
    path('categories/<int:category_id>/edit/', views.edit_category, name='edit_category'),
]
