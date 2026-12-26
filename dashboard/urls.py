from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('admin/', views.admin_analytics, name='admin_analytics'),
    path('warden/', views.warden_analytics, name='warden_analytics'),
    path('caretaker/', views.caretaker_analytics, name='caretaker_analytics'),
]
