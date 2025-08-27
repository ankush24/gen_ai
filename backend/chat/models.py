"""
Chat models for conversation and message management.

This module contains Django models for:
- Conversation: Represents a chat session
- Message: Individual messages in a conversation
- ChatSettings: User preferences for chat behavior
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Conversation(models.Model):
    """
    Represents a chat conversation session.
    
    Each conversation can contain multiple messages and has associated
    metadata like title, creation time, and user preferences.
    """
    
    title = models.CharField(max_length=255, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    # Conversation settings
    model = models.CharField(max_length=50, default='gpt-3.5-turbo')
    temperature = models.FloatField(default=0.7)
    max_tokens = models.IntegerField(default=1000)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.title or 'Untitled'} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def message_count(self):
        """Return the number of messages in this conversation."""
        return self.messages.count()
    
    @property
    def last_message(self):
        """Return the last message in this conversation."""
        return self.messages.last()


class Message(models.Model):
    """
    Represents an individual message in a conversation.
    
    Messages can be from the user (human) or the AI assistant.
    Each message contains the content, role, and metadata.
    """
    
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]
    
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    
    # OpenAI specific fields
    model_used = models.CharField(max_length=50, blank=True)
    tokens_used = models.IntegerField(null=True, blank=True)
    response_time = models.FloatField(null=True, blank=True)  # in seconds
    
    # Metadata
    is_error = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."


class ChatSettings(models.Model):
    """
    User preferences for chat behavior and OpenAI configuration.
    
    This model stores user-specific settings for:
    - Default model selection
    - Temperature and other parameters
    - UI preferences
    """
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # OpenAI settings
    default_model = models.CharField(max_length=50, default='gpt-3.5-turbo')
    default_temperature = models.FloatField(default=0.7)
    default_max_tokens = models.IntegerField(default=1000)
    
    # UI settings
    theme = models.CharField(max_length=20, default='light')
    auto_scroll = models.BooleanField(default=True)
    show_tokens = models.BooleanField(default=False)
    
    # Advanced settings
    enable_streaming = models.BooleanField(default=True)
    enable_function_calling = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Settings for {self.user.username}" 