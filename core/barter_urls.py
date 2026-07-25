from django.urls import path
from . import views_barter

app_name = 'barter'

urlpatterns = [
    path('', views_barter.barter_list, name='list'),
    path('create/', views_barter.barter_create, name='create'),
    path('<int:pk>/', views_barter.barter_detail, name='detail'),
    path('<int:pk>/edit/', views_barter.barter_edit, name='edit'),
    path('<int:pk>/message/', views_barter.barter_send_message, name='send_message'),
    path('<int:pk>/status/<str:status>/', views_barter.barter_update_status, name='update_status'),
    path('<int:pk>/rate/', views_barter.barter_rate, name='rate'),
    path('<int:pk>/delete/', views_barter.barter_delete, name='delete'),
    path('<int:pk>/messages/', views_barter.barter_messages, name='messages'),
    path('matches/', views_barter.barter_matches, name='matches'),
]
