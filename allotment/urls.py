from django.urls import path

from . import views

app_name = 'allotment'

urlpatterns = [
    path('admit-student/', views.admit_student, name='admit_student'),
    path('allot-bed/', views.allot_bed_view, name='allot_bed'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('warden-dashboard/', views.warden_dashboard, name='warden_dashboard'),
    path('students/', views.student_list, name='student_list'),
    path('students/<int:student_id>/', views.student_profile, name='student_profile'),
]
