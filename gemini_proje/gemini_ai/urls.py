from django.urls import path
from . import views

app_name = 'gemini_ai'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('chat/', views.chat_with_gemini, name='chat'),
    path('', views.chat_with_gemini, name='chat'),
]
