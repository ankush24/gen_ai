"""
Document models for document management and processing.

This module contains Django models for:
- Document: Represents uploaded documents
- DocumentChunk: Text chunks extracted from documents
- DocumentProcessing: Processing status and metadata
"""

import os
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import FileExtensionValidator


def document_upload_path(instance, filename):
    """
    Generate upload path for documents.
    
    Creates a unique path based on document type and filename.
    """
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('documents', instance.document_type, filename)


class Document(models.Model):
    """
    Represents an uploaded document.
    
    Stores document metadata, file information, and processing status.
    """
    
    DOCUMENT_TYPES = [
        ('pdf', 'PDF'),
        ('txt', 'Text'),
        ('docx', 'Word Document'),
        ('md', 'Markdown'),
        ('html', 'HTML'),
    ]
    
    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('processed', 'Processed'),
        ('failed', 'Failed'),
        ('archived', 'Archived'),
    ]
    
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    file = models.FileField(
        upload_to=document_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'txt', 'docx', 'md', 'html'])]
    )
    document_type = models.CharField(max_length=10, choices=DOCUMENT_TYPES)
    file_size = models.BigIntegerField(help_text="File size in bytes")
    
    # Processing information
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploaded')
    processing_started_at = models.DateTimeField(null=True, blank=True)
    processing_completed_at = models.DateTimeField(null=True, blank=True)
    processing_error = models.TextField(blank=True)
    
    # Metadata
    page_count = models.IntegerField(null=True, blank=True)
    word_count = models.IntegerField(null=True, blank=True)
    character_count = models.IntegerField(null=True, blank=True)
    
    # User and timestamps
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    uploaded_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.title} ({self.document_type.upper()})"
    
    @property
    def file_size_mb(self):
        """Return file size in megabytes."""
        return round(self.file_size / (1024 * 1024), 2)
    
    @property
    def is_processed(self):
        """Check if document has been processed successfully."""
        return self.status == 'processed'
    
    @property
    def is_failed(self):
        """Check if document processing failed."""
        return self.status == 'failed'
    
    @property
    def processing_duration(self):
        """Calculate processing duration in seconds."""
        if self.processing_started_at and self.processing_completed_at:
            return (self.processing_completed_at - self.processing_started_at).total_seconds()
        return None
    
    def get_chunks(self):
        """Get all chunks for this document."""
        return self.chunks.all().order_by('chunk_index')
    
    def get_chunk_count(self):
        """Get the number of chunks for this document."""
        return self.chunks.count()


class DocumentChunk(models.Model):
    """
    Represents a text chunk extracted from a document.
    
    Chunks are used for RAG (Retrieval-Augmented Generation) by breaking
    documents into smaller, searchable pieces.
    """
    
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks')
    chunk_index = models.IntegerField(help_text="Order of chunk in document")
    content = models.TextField()
    
    # Chunk metadata
    page_number = models.IntegerField(null=True, blank=True)
    start_char = models.IntegerField(null=True, blank=True)
    end_char = models.IntegerField(null=True, blank=True)
    
    # Vector embedding information
    embedding = models.JSONField(null=True, blank=True, help_text="Vector embedding for this chunk")
    embedding_model = models.CharField(max_length=50, blank=True)
    embedding_created_at = models.DateTimeField(null=True, blank=True)
    
    # Search metadata
    keywords = models.JSONField(default=list, blank=True, help_text="Extracted keywords")
    summary = models.TextField(blank=True, help_text="Brief summary of chunk content")
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['document', 'chunk_index']
        unique_together = ['document', 'chunk_index']
    
    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.document.title}"
    
    @property
    def word_count(self):
        """Return word count for this chunk."""
        return len(self.content.split())
    
    @property
    def character_count(self):
        """Return character count for this chunk."""
        return len(self.content)
    
    @property
    def has_embedding(self):
        """Check if chunk has been embedded."""
        return self.embedding is not None and self.embedding_model


class DocumentProcessing(models.Model):
    """
    Tracks document processing tasks and their status.
    
    Used for background processing and task management.
    """
    
    PROCESSING_TYPES = [
        ('text_extraction', 'Text Extraction'),
        ('chunking', 'Document Chunking'),
        ('embedding', 'Vector Embedding'),
        ('indexing', 'Search Indexing'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='processing_tasks')
    processing_type = models.CharField(max_length=20, choices=PROCESSING_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Task information
    task_id = models.CharField(max_length=255, blank=True, help_text="Celery task ID")
    progress = models.IntegerField(default=0, help_text="Progress percentage (0-100)")
    
    # Timing
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Results and errors
    result = models.JSONField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.processing_type} for {self.document.title}"
    
    @property
    def duration(self):
        """Calculate processing duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    @property
    def is_completed(self):
        """Check if processing is completed."""
        return self.status == 'completed'
    
    @property
    def is_failed(self):
        """Check if processing failed."""
        return self.status == 'failed'


class DocumentCollection(models.Model):
    """
    Represents a collection of documents.
    
    Allows grouping documents for better organization and search.
    """
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    # Collection settings
    is_public = models.BooleanField(default=False)
    allow_uploads = models.BooleanField(default=True)
    
    # Metadata
    document_count = models.IntegerField(default=0)
    total_size = models.BigIntegerField(default=0, help_text="Total size in bytes")
    
    # User and timestamps
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def total_size_mb(self):
        """Return total size in megabytes."""
        return round(self.total_size / (1024 * 1024), 2)
    
    def get_documents(self):
        """Get all documents in this collection."""
        return self.documents.all().order_by('-uploaded_at')
    
    def update_stats(self):
        """Update collection statistics."""
        documents = self.documents.all()
        self.document_count = documents.count()
        self.total_size = sum(doc.file_size for doc in documents)
        self.save(update_fields=['document_count', 'total_size']) 