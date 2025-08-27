"""
URL configuration for chat app.

This module defines the URL patterns for chat-related endpoints.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'conversations', views.ConversationViewSet, basename='conversation')
router.register(r'messages', views.MessageViewSet, basename='message')

# URL patterns
urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
    
    # Custom endpoints
    path('completion/', views.chat_completion, name='chat_completion'),
    path('streaming/', views.streaming_chat_completion, name='streaming_chat_completion'),
    path('models/', views.get_models, name='get_models'),
    path('settings/', views.chat_settings, name='chat_settings'),
    path('conversations/<int:conversation_id>/delete/', views.delete_conversation, name='delete_conversation'),
] 