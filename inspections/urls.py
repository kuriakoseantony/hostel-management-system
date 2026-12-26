from django.urls import path

from . import views

app_name = 'inspections'

urlpatterns = [
    path('log/', views.log_inspection, name='log_inspection'),
    path('', views.inspection_list, name='inspection_list'),
]
