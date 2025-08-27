"""
Serializers for chat models.

This module contains Django REST Framework serializers for:
- Conversation serialization
- Message serialization
- Chat settings serialization
"""

from rest_framework import serializers
from .models import Conversation, Message, ChatSettings


class MessageSerializer(serializers.ModelSerializer):
    """
    Serializer for Message model.
    
    Handles serialization of individual messages in conversations.
    """
    
    class Meta:
        model = Message
        fields = [
            'id', 'role', 'content', 'created_at', 'model_used',
            'tokens_used', 'response_time', 'is_error', 'error_message'
        ]
        read_only_fields = [
            'id', 'created_at', 'model_used', 'tokens_used',
            'response_time', 'is_error', 'error_message'
        ]


class ConversationSerializer(serializers.ModelSerializer):
    """
    Serializer for Conversation model.
    
    Includes messages and provides methods for conversation management.
    """
    
    messages = MessageSerializer(many=True, read_only=True)
    message_count = serializers.ReadOnlyField()
    last_message = serializers.ReadOnlyField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'created_at', 'updated_at', 'is_active',
            'model', 'temperature', 'max_tokens', 'messages',
            'message_count', 'last_message'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'message_count', 'last_message']


class ConversationListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for conversation listing.
    
    Used when listing conversations without full message details.
    """
    
    message_count = serializers.ReadOnlyField()
    last_message_preview = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'created_at', 'updated_at', 'is_active',
            'model', 'message_count', 'last_message_preview'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'message_count', 'last_message_preview']
    
    def get_last_message_preview(self, obj):
        """Get a preview of the last message in the conversation."""
        last_message = obj.messages.last()
        if last_message:
            return last_message.content[:100] + "..." if len(last_message.content) > 100 else last_message.content
        return "No messages"


class ChatRequestSerializer(serializers.Serializer):
    """
    Serializer for chat request data.
    
    Handles incoming chat requests with message content and optional parameters.
    """
    
    message = serializers.CharField(max_length=10000)
    conversation_id = serializers.IntegerField(required=False, allow_null=True)
    model = serializers.CharField(max_length=50, required=False)
    temperature = serializers.FloatField(required=False, min_value=0.0, max_value=2.0)
    max_tokens = serializers.IntegerField(required=False, min_value=1, max_value=4000)
    stream = serializers.BooleanField(required=False, default=False)
    
    def validate(self, data):
        """Validate the chat request data."""
        # Ensure message is not empty
        if not data.get('message', '').strip():
            raise serializers.ValidationError("Message cannot be empty")
        
        return data


class ChatResponseSerializer(serializers.Serializer):
    """
    Serializer for chat response data.
    
    Handles outgoing chat responses with AI-generated content.
    """
    
    message = serializers.CharField()
    conversation_id = serializers.IntegerField()
    message_id = serializers.IntegerField()
    model_used = serializers.CharField()
    tokens_used = serializers.IntegerField(required=False)
    response_time = serializers.FloatField(required=False)
    is_streaming = serializers.BooleanField(default=False)


class ChatSettingsSerializer(serializers.ModelSerializer):
    """
    Serializer for ChatSettings model.
    
    Handles user preferences for chat behavior.
    """
    
    class Meta:
        model = ChatSettings
        fields = [
            'default_model', 'default_temperature', 'default_max_tokens',
            'theme', 'auto_scroll', 'show_tokens', 'enable_streaming',
            'enable_function_calling', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class ModelInfoSerializer(serializers.Serializer):
    """
    Serializer for OpenAI model information.
    
    Provides information about available models and their capabilities.
    """
    
    model_id = serializers.CharField()
    name = serializers.CharField()
    description = serializers.CharField()
    max_tokens = serializers.IntegerField()
    supports_function_calling = serializers.BooleanField()
    supports_streaming = serializers.BooleanField()
    cost_per_1k_tokens = serializers.DictField()


class StreamingMessageSerializer(serializers.Serializer):
    """
    Serializer for streaming message chunks.
    
    Used for real-time streaming of AI responses.
    """
    
    content = serializers.CharField()
    is_complete = serializers.BooleanField()
    message_id = serializers.IntegerField()
    conversation_id = serializers.IntegerField() 