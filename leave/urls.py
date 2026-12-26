from django.urls import path

from . import views

app_name = 'leave'

urlpatterns = [
    path('apply/', views.apply_leave, name='apply_leave'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),

    path('caretaker-dashboard/', views.caretaker_dashboard, name='caretaker_dashboard'),
    path('<int:leave_id>/verify/', views.verify_leave_view, name='verify_leave'),

    path('warden-dashboard/', views.warden_dashboard, name='warden_dashboard'),
    path('<int:leave_id>/approve/', views.approve_leave_view, name='approve_leave'),

    path('<int:leave_id>/reject/', views.reject_leave_view, name='reject_leave'),
]
