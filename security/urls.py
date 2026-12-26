from django.urls import path

from . import views

app_name = 'security'

urlpatterns = [
    path('dashboard/', views.security_dashboard, name='security_dashboard'),
    path('<int:leave_id>/gate-out/', views.gate_out_view, name='gate_out'),
    path('<int:log_id>/gate-in/', views.gate_in_view, name='gate_in'),

    path('patrol/', views.log_patrol, name='log_patrol'),
    path('patrol/<int:block_id>/log/', views.log_patrol_visit, name='log_patrol_visit'),
    path('patrol-log/', views.patrol_log_list, name='patrol_log_list'),
]
