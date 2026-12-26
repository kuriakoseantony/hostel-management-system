from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_home, name='home'),
    path('all/', views.combined_report_view, name='combined_report'),
    path('all/pdf/', views.combined_report_pdf, name='combined_report_pdf'),
    path('<slug:module_slug>/', views.report_view, name='report'),
    path('<slug:module_slug>/pdf/', views.report_pdf, name='report_pdf'),
]
