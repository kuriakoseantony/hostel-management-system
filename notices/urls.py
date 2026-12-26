from django.urls import path

from . import views

app_name = 'notices'

urlpatterns = [
    path('post/', views.post_notice, name='post_notice'),
    path('', views.notice_list, name='notice_list'),
]
