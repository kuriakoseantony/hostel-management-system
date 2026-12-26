from django.urls import path
from . import views

app_name = 'hostels'

urlpatterns = [
    path('', views.hostel_list, name='hostel_list'),
    path('add/', views.add_hostel, name='add_hostel'),
    path('<int:hostel_id>/edit/', views.edit_hostel, name='edit_hostel'),
    path('<int:hostel_id>/blocks/', views.block_list, name='block_list'),
    path('<int:hostel_id>/blocks/add/', views.add_block, name='add_block'),
    path('blocks/<int:block_id>/rooms/', views.room_list, name='room_list'),
    path('blocks/<int:block_id>/rooms/add/', views.add_room, name='add_room'),
    path('rooms/<int:room_id>/beds/', views.bed_list, name='bed_list'),
    path('rooms/<int:room_id>/beds/add/', views.add_bed, name='add_bed'),
]
