"""
Chat views for handling API endpoints and chat functionality.

This module contains Django REST Framework views for:
- Conversation management
- Message handling
- Chat responses
- Settings management
"""

import json
import logging
from django.http import StreamingHttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from .models import Conversation, Message, ChatSettings
from .serializers import (
    ConversationSerializer, ConversationListSerializer, MessageSerializer,
    ChatRequestSerializer, ChatResponseSerializer, ChatSettingsSerializer,
    ModelInfoSerializer, StreamingMessageSerializer
)
from .services import ConversationService, OpenAIService

logger = logging.getLogger(__name__)


class ConversationViewSet(ModelViewSet):
    """
    ViewSet for conversation management.
    
    Provides CRUD operations for conversations.
    """
    
    serializer_class = ConversationSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        """Get conversations for the current user."""
        # For demo purposes, return all conversations
        # In production, filter by user
        return Conversation.objects.filter(is_active=True).order_by('-updated_at')
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return ConversationListSerializer
        return ConversationSerializer
    
    def perform_create(self, serializer):
        """Create a new conversation."""
        conversation_service = ConversationService()
        conversation = conversation_service.create_conversation(
            user=self.request.user if self.request.user.is_authenticated else None,
            title=serializer.validated_data.get('title', ''),
            model=serializer.validated_data.get('model', 'gpt-3.5-turbo'),
            temperature=serializer.validated_data.get('temperature', 0.7),
            max_tokens=serializer.validated_data.get('max_tokens', 1000)
        )
        serializer.instance = conversation


class MessageViewSet(ModelViewSet):
    """
    ViewSet for message management.
    
    Provides CRUD operations for messages.
    """
    
    serializer_class = MessageSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        """Get messages for a specific conversation."""
        conversation_id = self.kwargs.get('conversation_pk')
        return Message.objects.filter(conversation_id=conversation_id).order_by('created_at')


@api_view(['POST'])
@permission_classes([AllowAny])
def chat_completion(request):
    """
    Handle chat completion requests.
    
    Accepts a user message and returns an AI response.
    Supports both streaming and non-streaming responses.
    """
    try:
        # Validate request data
        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        conversation_service = ConversationService()
        
        # Get or create conversation
        conversation_id = data.get('conversation_id')
        if conversation_id:
            conversation = conversation_service.get_conversation(conversation_id)
            if not conversation:
                return Response(
                    {'error': 'Conversation not found'}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Create new conversation
            conversation = conversation_service.create_conversation(
                user=request.user if request.user.is_authenticated else None,
                model=data.get('model', 'gpt-3.5-turbo'),
                temperature=data.get('temperature', 0.7),
                max_tokens=data.get('max_tokens', 1000)
            )
        
        # Update conversation settings if provided
        if data.get('model'):
            conversation.model = data['model']
        if data.get('temperature') is not None:
            conversation.temperature = data['temperature']
        if data.get('max_tokens'):
            conversation.max_tokens = data['max_tokens']
        conversation.save()
        
        # Generate response
        response_data = conversation_service.generate_response(
            conversation=conversation,
            user_message=data['message'],
            stream=data.get('stream', False)
        )
        
        # Return response
        response_serializer = ChatResponseSerializer(data=response_data)
        if response_serializer.is_valid():
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        else:
            return Response(response_serializer.errors, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        logger.error(f"Error in chat completion: {e}")
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def streaming_chat_completion(request):
    """
    Handle streaming chat completion requests.
    
    Returns a streaming response with real-time AI response chunks.
    """
    try:
        # Validate request data
        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        conversation_service = ConversationService()
        
        # Get or create conversation
        conversation_id = data.get('conversation_id')
        if conversation_id:
            conversation = conversation_service.get_conversation(conversation_id)
            if not conversation:
                return Response(
                    {'error': 'Conversation not found'}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            conversation = conversation_service.create_conversation(
                user=request.user if request.user.is_authenticated else None,
                model=data.get('model', 'gpt-3.5-turbo'),
                temperature=data.get('temperature', 0.7),
                max_tokens=data.get('max_tokens', 1000)
            )
        
        # Add user message
        user_msg = conversation_service.add_message(
            conversation=conversation,
            role="user",
            content=data['message']
        )
        
        # Get conversation history
        messages = conversation_service.format_messages_for_openai(conversation)
        
        # Create streaming response
        def generate_stream():
            """Generate streaming response chunks."""
            openai_service = OpenAIService()
            response_content = ""
            
            try:
                for chunk in openai_service.stream_chat_completion(
                    messages=messages,
                    model=conversation.model,
                    temperature=conversation.temperature,
                    max_tokens=conversation.max_tokens
                ):
                    response_content += chunk
                    
                    # Create streaming message data
                    stream_data = {
                        'content': chunk,
                        'is_complete': False,
                        'message_id': None,
                        'conversation_id': conversation.id
                    }
                    
                    yield f"data: {json.dumps(stream_data)}\n\n"
                
                # Add final message to database
                assistant_msg = conversation_service.add_message(
                    conversation=conversation,
                    role="assistant",
                    content=response_content,
                    model_used=conversation.model
                )
                
                # Send completion signal
                final_data = {
                    'content': '',
                    'is_complete': True,
                    'message_id': assistant_msg.id,
                    'conversation_id': conversation.id
                }
                yield f"data: {json.dumps(final_data)}\n\n"
                
            except Exception as e:
                logger.error(f"Error in streaming response: {e}")
                error_data = {
                    'content': f"Error: {str(e)}",
                    'is_complete': True,
                    'message_id': None,
                    'conversation_id': conversation.id,
                    'error': True
                }
                yield f"data: {json.dumps(error_data)}\n\n"
        
        return StreamingHttpResponse(
            generate_stream(),
            content_type='text/plain',
            headers={'Cache-Control': 'no-cache', 'Connection': 'keep-alive'}
        )
        
    except Exception as e:
        logger.error(f"Error in streaming chat completion: {e}")
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def get_models(request):
    """
    Get available OpenAI models.
    
    Returns information about available models and their capabilities.
    """
    try:
        openai_service = OpenAIService()
        models = openai_service.get_available_models()
        
        serializer = ModelInfoSerializer(models, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting models: {e}")
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def chat_settings(request):
    """
    Get or update chat settings.
    
    Handles user preferences for chat behavior.
    """
    try:
        # For demo purposes, create settings for anonymous user
        # In production, use authenticated user
        user = request.user if request.user.is_authenticated else None
        
        if request.method == 'GET':
            # Get settings
            if user:
                settings_obj, created = ChatSettings.objects.get_or_create(user=user)
            else:
                # Return default settings for anonymous users
                default_settings = {
                    'default_model': 'gpt-3.5-turbo',
                    'default_temperature': 0.7,
                    'default_max_tokens': 1000,
                    'theme': 'light',
                    'auto_scroll': True,
                    'show_tokens': False,
                    'enable_streaming': True,
                    'enable_function_calling': True
                }
                return Response(default_settings, status=status.HTTP_200_OK)
            
            serializer = ChatSettingsSerializer(settings_obj)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        elif request.method == 'PUT':
            # Update settings
            if not user:
                return Response(
                    {'error': 'Authentication required'}, 
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            settings_obj, created = ChatSettings.objects.get_or_create(user=user)
            serializer = ChatSettingsSerializer(settings_obj, data=request.data, partial=True)
            
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
                
    except Exception as e:
        logger.error(f"Error in chat settings: {e}")
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_conversation(request, conversation_id):
    """
    Delete a conversation.
    
    Soft deletes a conversation and all its messages.
    """
    try:
        conversation_service = ConversationService()
        conversation = conversation_service.get_conversation(conversation_id)
        
        if not conversation:
            return Response(
                {'error': 'Conversation not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions (in production, verify user ownership)
        success = conversation_service.delete_conversation(conversation)
        
        if success:
            return Response({'message': 'Conversation deleted'}, status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': 'Failed to delete conversation'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    except Exception as e:
        logger.error(f"Error deleting conversation: {e}")
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        ) 