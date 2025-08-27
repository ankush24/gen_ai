"""
RAG models for vector storage and retrieval.

This module contains Django models for:
- VectorStore: Vector database configuration
- Embedding: Vector embeddings for documents
- SearchQuery: Search query history and results
"""

import json
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.serializers.json import DjangoJSONEncoder


class VectorStore(models.Model):
    """
    Configuration for vector database storage.
    
    Manages different vector stores and their configurations.
    """
    
    STORE_TYPES = [
        ('chroma', 'ChromaDB'),
        ('pinecone', 'Pinecone'),
        ('weaviate', 'Weaviate'),
        ('qdrant', 'Qdrant'),
    ]
    
    name = models.CharField(max_length=255)
    store_type = models.CharField(max_length=20, choices=STORE_TYPES)
    description = models.TextField(blank=True)
    
    # Configuration
    config = models.JSONField(default=dict, encoder=DjangoJSONEncoder)
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    # Statistics
    document_count = models.IntegerField(default=0)
    embedding_count = models.IntegerField(default=0)
    total_dimensions = models.IntegerField(default=0)
    
    # User and timestamps
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.store_type})"
    
    def get_config(self, key=None):
        """Get configuration value."""
        if key:
            return self.config.get(key)
        return self.config
    
    def set_config(self, key, value):
        """Set configuration value."""
        self.config[key] = value
        self.save(update_fields=['config', 'updated_at'])


class Embedding(models.Model):
    """
    Vector embeddings for document chunks.
    
    Stores vector representations of text chunks for similarity search.
    """
    
    # Reference to document chunk
    chunk = models.ForeignKey('documents.DocumentChunk', on_delete=models.CASCADE, related_name='embeddings')
    vector_store = models.ForeignKey(VectorStore, on_delete=models.CASCADE, related_name='embeddings')
    
    # Embedding data
    vector = models.JSONField(encoder=DjangoJSONEncoder, help_text="Vector embedding as list of floats")
    dimensions = models.IntegerField(help_text="Number of dimensions in vector")
    
    # Metadata
    model_name = models.CharField(max_length=100, help_text="Embedding model used")
    model_version = models.CharField(max_length=50, blank=True)
    
    # Search metadata
    metadata = models.JSONField(default=dict, encoder=DjangoJSONEncoder)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['chunk', 'vector_store']
    
    def __str__(self):
        return f"Embedding for {self.chunk} in {self.vector_store.name}"
    
    @property
    def vector_list(self):
        """Return vector as list."""
        if isinstance(self.vector, list):
            return self.vector
        return json.loads(self.vector) if isinstance(self.vector, str) else []
    
    def get_metadata(self, key=None):
        """Get metadata value."""
        if key:
            return self.metadata.get(key)
        return self.metadata
    
    def set_metadata(self, key, value):
        """Set metadata value."""
        self.metadata[key] = value
        self.save(update_fields=['metadata', 'updated_at'])


class SearchQuery(models.Model):
    """
    Search query history and results.
    
    Tracks search queries and their results for analytics and improvement.
    """
    
    # Query information
    query_text = models.TextField()
    query_embedding = models.JSONField(null=True, blank=True, encoder=DjangoJSONEncoder)
    
    # Search parameters
    vector_store = models.ForeignKey(VectorStore, on_delete=models.CASCADE, related_name='search_queries')
    top_k = models.IntegerField(default=5, help_text="Number of results to retrieve")
    similarity_threshold = models.FloatField(default=0.7, help_text="Minimum similarity score")
    
    # Results
    results = models.JSONField(default=list, encoder=DjangoJSONEncoder)
    total_results = models.IntegerField(default=0)
    search_time = models.FloatField(null=True, blank=True, help_text="Search time in seconds")
    
    # User and context
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    # Feedback
    is_relevant = models.BooleanField(null=True, blank=True)
    user_feedback = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Search: {self.query_text[:50]}..."
    
    @property
    def query_embedding_list(self):
        """Return query embedding as list."""
        if isinstance(self.query_embedding, list):
            return self.query_embedding
        return json.loads(self.query_embedding) if isinstance(self.query_embedding, str) else []
    
    def get_results(self):
        """Get search results as list."""
        if isinstance(self.results, list):
            return self.results
        return json.loads(self.results) if isinstance(self.results, str) else []
    
    def set_results(self, results):
        """Set search results."""
        self.results = results
        self.total_results = len(results)
        self.save(update_fields=['results', 'total_results', 'updated_at'])


class RAGSession(models.Model):
    """
    RAG session for conversation context.
    
    Manages RAG-enhanced conversations with document context.
    """
    
    # Session information
    title = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    
    # Configuration
    vector_store = models.ForeignKey(VectorStore, on_delete=models.CASCADE, related_name='rag_sessions')
    max_context_chunks = models.IntegerField(default=5, help_text="Maximum chunks to include in context")
    similarity_threshold = models.FloatField(default=0.7, help_text="Minimum similarity for retrieval")
    
    # Statistics
    message_count = models.IntegerField(default=0)
    search_count = models.IntegerField(default=0)
    total_tokens_used = models.IntegerField(default=0)
    
    # User and timestamps
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"RAG Session: {self.title or 'Untitled'}"
    
    def get_messages(self):
        """Get all messages in this session."""
        return self.messages.all().order_by('created_at')
    
    def get_search_queries(self):
        """Get all search queries in this session."""
        return self.search_queries.all().order_by('created_at')


class RAGMessage(models.Model):
    """
    Messages in RAG-enhanced conversations.
    
    Stores messages with retrieved context and metadata.
    """
    
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]
    
    # Message content
    session = models.ForeignKey(RAGSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    
    # RAG-specific fields
    retrieved_chunks = models.JSONField(default=list, encoder=DjangoJSONEncoder)
    context_used = models.TextField(blank=True, help_text="Context provided to LLM")
    search_queries = models.ManyToManyField(SearchQuery, blank=True, related_name='rag_messages')
    
    # Metadata
    tokens_used = models.IntegerField(null=True, blank=True)
    model_used = models.CharField(max_length=50, blank=True)
    response_time = models.FloatField(null=True, blank=True)
    
    # Feedback
    is_helpful = models.BooleanField(null=True, blank=True)
    user_feedback = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."
    
    @property
    def chunk_count(self):
        """Return number of retrieved chunks."""
        return len(self.retrieved_chunks) if isinstance(self.retrieved_chunks, list) else 0
    
    def get_retrieved_chunks(self):
        """Get retrieved chunks as list."""
        if isinstance(self.retrieved_chunks, list):
            return self.retrieved_chunks
        return json.loads(self.retrieved_chunks) if isinstance(self.retrieved_chunks, str) else []
    
    def set_retrieved_chunks(self, chunks):
        """Set retrieved chunks."""
        self.retrieved_chunks = chunks
        self.save(update_fields=['retrieved_chunks', 'updated_at'])


class EmbeddingModel(models.Model):
    """
    Configuration for embedding models.
    
    Manages different embedding models and their settings.
    """
    
    MODEL_TYPES = [
        ('openai', 'OpenAI'),
        ('sentence_transformers', 'Sentence Transformers'),
        ('huggingface', 'Hugging Face'),
        ('custom', 'Custom'),
    ]
    
    name = models.CharField(max_length=255)
    model_type = models.CharField(max_length=30, choices=MODEL_TYPES)
    model_id = models.CharField(max_length=255, help_text="Model identifier")
    
    # Configuration
    dimensions = models.IntegerField(help_text="Output dimensions")
    max_tokens = models.IntegerField(default=512, help_text="Maximum input tokens")
    
    # Settings
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    # Metadata
    description = models.TextField(blank=True)
    version = models.CharField(max_length=50, blank=True)
    config = models.JSONField(default=dict, encoder=DjangoJSONEncoder)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.model_type})"
    
    def get_config(self, key=None):
        """Get configuration value."""
        if key:
            return self.config.get(key)
        return self.config
    
    def set_config(self, key, value):
        """Set configuration value."""
        self.config[key] = value
        self.save(update_fields=['config', 'updated_at']) 