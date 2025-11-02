from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('gemini_ai.urls')),  # Root URL for the chat interface
]
