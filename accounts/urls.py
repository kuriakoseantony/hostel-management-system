from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.HostelLoginView.as_view(), name='login'),
    path('logout/', views.HostelLogoutView.as_view(), name='logout'),
    path('', views.role_redirect, name='role_redirect'),
    path('add-staff/', views.add_staff, name='add_staff'),
    path('staff/', views.staff_list, name='staff_list'),
    path('accounts/', views.user_accounts, name='user_accounts'),
    path('accounts/<int:user_id>/reset-password/', views.reset_user_password, name='reset_user_password'),
    path('staff/<int:user_id>/assign/', views.assign_staff_scope, name='assign_staff_scope'),
]
