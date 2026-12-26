from django.urls import path

from . import views

app_name = 'billing'

urlpatterns = [
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('<int:bill_id>/pay/', views.pay_bill, name='pay_bill'),
    path('<int:bill_id>/receipt/', views.receipt, name='receipt'),
    path('<int:bill_id>/receipt/pdf/', views.receipt_pdf, name='receipt_pdf'),

    path('warden-dashboard/', views.warden_dashboard, name='warden_dashboard'),
    path('<int:payment_id>/verify/', views.verify_payment_view, name='verify_payment'),
]
