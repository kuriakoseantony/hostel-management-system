from django.urls import path

from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.notification_list, name='list'),
    path('<int:notification_id>/go/', views.mark_read_and_go, name='mark_read_and_go'),
    path('mark-all-read/', views.mark_all_read, name='mark_all_read'),
]
