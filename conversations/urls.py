# conversations/urls.py
from django.urls import path
from . import views

app_name = 'conversations'

urlpatterns = [
    path('send/<int:recipient_id>/', views.send_message, name='send_message'),
    path('inbox/', views.inbox, name='inbox'),
    path('thread/<int:thread_id>/', views.thread_detail, name='thread_detail'),
]