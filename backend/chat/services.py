"""
Chat services for OpenAI integration and conversation management.

This module contains business logic for:
- OpenAI API integration
- Conversation management
- Message processing
- Streaming responses
"""

import time
import logging
from typing import List, Dict, Any, Optional, Generator
from django.conf import settings
from django.utils import timezone
from openai import OpenAI
from .models import Conversation, Message, ChatSettings

logger = logging.getLogger(__name__)


class OpenAIService:
    """
    Service class for OpenAI API integration.
    
    Handles all interactions with OpenAI API including:
    - Chat completions
    - Streaming responses
    - Model information
    - Error handling
    """
    
    def __init__(self):
        """Initialize OpenAI client."""
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.default_model = settings.OPENAI_MODEL
        self.default_max_tokens = settings.OPENAI_MAX_TOKENS
        self.default_temperature = settings.OPENAI_TEMPERATURE
    
    def get_available_models(self) -> List[Dict[str, Any]]:
        """
        Get list of available OpenAI models.
        
        Returns:
            List of model information dictionaries
        """
        try:
            models = self.client.models.list()
            available_models = []
            
            # Filter for chat models
            chat_models = ['gpt-4', 'gpt-3.5-turbo', 'gpt-4-turbo']
            
            for model in models.data:
                if any(chat_model in model.id for chat_model in chat_models):
                    model_info = {
                        'model_id': model.id,
                        'name': model.id.replace('-', ' ').title(),
                        'description': f"OpenAI {model.id} model",
                        'max_tokens': 4096 if 'gpt-4' in model.id else 2048,
                        'supports_function_calling': 'gpt-4' in model.id or 'gpt-3.5-turbo' in model.id,
                        'supports_streaming': True,
                        'cost_per_1k_tokens': {
                            'input': 0.03 if 'gpt-4' in model.id else 0.0015,
                            'output': 0.06 if 'gpt-4' in model.id else 0.002
                        }
                    }
                    available_models.append(model_info)
            
            return available_models
            
        except Exception as e:
            logger.error(f"Error fetching models: {e}")
            return []
    
    def create_chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = None,
        temperature: float = None,
        max_tokens: int = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Create a chat completion with OpenAI.
        
        Args:
            messages: List of message dictionaries
            model: Model to use for completion
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            
        Returns:
            OpenAI response dictionary
        """
        try:
            # Use defaults if not provided
            model = model or self.default_model
            temperature = temperature or self.default_temperature
            max_tokens = max_tokens or self.default_max_tokens
            
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error creating chat completion: {e}")
            raise
    
    def stream_chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = None,
        temperature: float = None,
        max_tokens: int = None
    ) -> Generator[str, None, None]:
        """
        Stream a chat completion response.
        
        Args:
            messages: List of message dictionaries
            model: Model to use for completion
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Yields:
            Chunks of the response
        """
        try:
            response = self.create_chat_completion(
                messages=messages,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"Error streaming chat completion: {e}")
            yield f"Error: {str(e)}"


class ConversationService:
    """
    Service class for conversation management.
    
    Handles conversation creation, message management, and history.
    """
    
    def __init__(self):
        """Initialize conversation service."""
        self.openai_service = OpenAIService()
    
    def create_conversation(
        self,
        user=None,
        title: str = "",
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Conversation:
        """
        Create a new conversation.
        
        Args:
            user: User creating the conversation
            title: Conversation title
            model: Model to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            
        Returns:
            Created conversation object
        """
        conversation = Conversation.objects.create(
            user=user,
            title=title,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        logger.info(f"Created conversation {conversation.id}")
        return conversation
    
    def get_conversation(self, conversation_id: int) -> Optional[Conversation]:
        """
        Get a conversation by ID.
        
        Args:
            conversation_id: ID of the conversation
            
        Returns:
            Conversation object or None
        """
        try:
            return Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            return None
    
    def get_user_conversations(self, user) -> List[Conversation]:
        """
        Get all conversations for a user.
        
        Args:
            user: User to get conversations for
            
        Returns:
            List of conversations
        """
        return Conversation.objects.filter(user=user, is_active=True).order_by('-updated_at')
    
    def add_message(
        self,
        conversation: Conversation,
        role: str,
        content: str,
        model_used: str = "",
        tokens_used: int = None,
        response_time: float = None,
        is_error: bool = False,
        error_message: str = ""
    ) -> Message:
        """
        Add a message to a conversation.
        
        Args:
            conversation: Conversation to add message to
            role: Message role (user, assistant, system)
            content: Message content
            model_used: Model used for generation
            tokens_used: Number of tokens used
            response_time: Response time in seconds
            is_error: Whether this is an error message
            error_message: Error message if applicable
            
        Returns:
            Created message object
        """
        message = Message.objects.create(
            conversation=conversation,
            role=role,
            content=content,
            model_used=model_used,
            tokens_used=tokens_used,
            response_time=response_time,
            is_error=is_error,
            error_message=error_message
        )
        
        # Update conversation timestamp
        conversation.updated_at = timezone.now()
        conversation.save(update_fields=['updated_at'])
        
        logger.info(f"Added {role} message to conversation {conversation.id}")
        return message
    
    def get_conversation_messages(self, conversation: Conversation) -> List[Message]:
        """
        Get all messages in a conversation.
        
        Args:
            conversation: Conversation to get messages for
            
        Returns:
            List of messages
        """
        return conversation.messages.all().order_by('created_at')
    
    def format_messages_for_openai(self, conversation: Conversation) -> List[Dict[str, str]]:
        """
        Format conversation messages for OpenAI API.
        
        Args:
            conversation: Conversation to format
            
        Returns:
            List of message dictionaries for OpenAI
        """
        messages = []
        
        # Add system message if needed
        system_message = "You are a helpful AI assistant. Provide clear, accurate, and helpful responses."
        messages.append({"role": "system", "content": system_message})
        
        # Add conversation messages
        for message in self.get_conversation_messages(conversation):
            messages.append({
                "role": message.role,
                "content": message.content
            })
        
        return messages
    
    def generate_response(
        self,
        conversation: Conversation,
        user_message: str,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Generate an AI response for a user message.
        
        Args:
            conversation: Conversation to add response to
            user_message: User's message
            stream: Whether to stream the response
            
        Returns:
            Response dictionary with message and metadata
        """
        start_time = time.time()
        
        try:
            # Add user message
            user_msg = self.add_message(
                conversation=conversation,
                role="user",
                content=user_message
            )
            
            # Get conversation history
            messages = self.format_messages_for_openai(conversation)
            
            # Generate AI response
            if stream:
                # Handle streaming response
                response_content = ""
                for chunk in self.openai_service.stream_chat_completion(
                    messages=messages,
                    model=conversation.model,
                    temperature=conversation.temperature,
                    max_tokens=conversation.max_tokens
                ):
                    response_content += chunk
                
                # Add assistant message
                assistant_msg = self.add_message(
                    conversation=conversation,
                    role="assistant",
                    content=response_content,
                    model_used=conversation.model,
                    response_time=time.time() - start_time
                )
                
                return {
                    "message": response_content,
                    "conversation_id": conversation.id,
                    "message_id": assistant_msg.id,
                    "model_used": conversation.model,
                    "response_time": time.time() - start_time,
                    "is_streaming": True
                }
            else:
                # Handle non-streaming response
                response = self.openai_service.create_chat_completion(
                    messages=messages,
                    model=conversation.model,
                    temperature=conversation.temperature,
                    max_tokens=conversation.max_tokens
                )
                
                response_content = response.choices[0].message.content
                tokens_used = response.usage.total_tokens if hasattr(response, 'usage') else None
                
                # Add assistant message
                assistant_msg = self.add_message(
                    conversation=conversation,
                    role="assistant",
                    content=response_content,
                    model_used=conversation.model,
                    tokens_used=tokens_used,
                    response_time=time.time() - start_time
                )
                
                return {
                    "message": response_content,
                    "conversation_id": conversation.id,
                    "message_id": assistant_msg.id,
                    "model_used": conversation.model,
                    "tokens_used": tokens_used,
                    "response_time": time.time() - start_time,
                    "is_streaming": False
                }
                
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            
            # Add error message
            error_msg = self.add_message(
                conversation=conversation,
                role="assistant",
                content=f"Sorry, I encountered an error: {str(e)}",
                is_error=True,
                error_message=str(e),
                response_time=time.time() - start_time
            )
            
            return {
                "message": f"Sorry, I encountered an error: {str(e)}",
                "conversation_id": conversation.id,
                "message_id": error_msg.id,
                "model_used": conversation.model,
                "response_time": time.time() - start_time,
                "is_streaming": False,
                "error": True
            }
    
    def delete_conversation(self, conversation: Conversation) -> bool:
        """
        Delete a conversation (soft delete).
        
        Args:
            conversation: Conversation to delete
            
        Returns:
            True if successful
        """
        try:
            conversation.is_active = False
            conversation.save(update_fields=['is_active'])
            logger.info(f"Deleted conversation {conversation.id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting conversation: {e}")
            return False 