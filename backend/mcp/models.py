"""
MCP models for Model Context Protocol and tool calling.

This module contains Django models for:
- Tool: Available tools/functions for LLM
- ToolCall: Individual tool execution instances
- ToolResult: Results from tool executions
- ToolSession: Session management for tool calls
"""

import json
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.serializers.json import DjangoJSONEncoder


class Tool(models.Model):
    """
    Represents an available tool/function for the LLM.
    
    Defines tools that can be called by the language model.
    """
    
    TOOL_TYPES = [
        ('function', 'Function'),
        ('api', 'API'),
        ('database', 'Database'),
        ('file', 'File Operation'),
        ('web', 'Web Service'),
        ('custom', 'Custom'),
    ]
    
    name = models.CharField(max_length=255, unique=True)
    display_name = models.CharField(max_length=255)
    description = models.TextField()
    tool_type = models.CharField(max_length=20, choices=TOOL_TYPES)
    
    # Function definition
    function_name = models.CharField(max_length=255, help_text="Actual function name to call")
    parameters = models.JSONField(default=dict, encoder=DjangoJSONEncoder, help_text="Function parameters schema")
    return_type = models.CharField(max_length=100, blank=True, help_text="Expected return type")
    
    # Configuration
    is_active = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True)
    requires_auth = models.BooleanField(default=False)
    
    # Metadata
    version = models.CharField(max_length=50, default='1.0.0')
    author = models.CharField(max_length=255, blank=True)
    tags = models.JSONField(default=list, encoder=DjangoJSONEncoder)
    
    # Usage statistics
    call_count = models.IntegerField(default=0)
    success_count = models.IntegerField(default=0)
    error_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.display_name} ({self.tool_type})"
    
    @property
    def success_rate(self):
        """Calculate success rate percentage."""
        if self.call_count == 0:
            return 0
        return round((self.success_count / self.call_count) * 100, 2)
    
    def get_parameters(self):
        """Get parameters as dict."""
        if isinstance(self.parameters, dict):
            return self.parameters
        return json.loads(self.parameters) if isinstance(self.parameters, str) else {}
    
    def get_tags(self):
        """Get tags as list."""
        if isinstance(self.tags, list):
            return self.tags
        return json.loads(self.tags) if isinstance(self.tags, str) else []
    
    def increment_call_count(self, success=True):
        """Increment call statistics."""
        self.call_count += 1
        if success:
            self.success_count += 1
        else:
            self.error_count += 1
        self.save(update_fields=['call_count', 'success_count', 'error_count'])


class ToolCall(models.Model):
    """
    Represents an individual tool execution.
    
    Tracks each time a tool is called by the LLM.
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Tool reference
    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name='calls')
    
    # Call information
    call_id = models.CharField(max_length=255, unique=True, help_text="Unique call identifier")
    arguments = models.JSONField(default=dict, encoder=DjangoJSONEncoder, help_text="Arguments passed to tool")
    
    # Execution details
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    execution_time = models.FloatField(null=True, blank=True, help_text="Execution time in seconds")
    
    # Results
    result = models.JSONField(null=True, blank=True, encoder=DjangoJSONEncoder)
    error_message = models.TextField(blank=True)
    error_type = models.CharField(max_length=100, blank=True)
    
    # Context
    session = models.ForeignKey('ToolSession', on_delete=models.CASCADE, related_name='tool_calls', null=True, blank=True)
    conversation_id = models.IntegerField(null=True, blank=True)
    message_id = models.IntegerField(null=True, blank=True)
    
    # User and metadata
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.tool.name} call {self.call_id}"
    
    @property
    def is_completed(self):
        """Check if tool call is completed."""
        return self.status == 'completed'
    
    @property
    def is_failed(self):
        """Check if tool call failed."""
        return self.status == 'failed'
    
    @property
    def duration(self):
        """Calculate execution duration."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    def get_arguments(self):
        """Get arguments as dict."""
        if isinstance(self.arguments, dict):
            return self.arguments
        return json.loads(self.arguments) if isinstance(self.arguments, str) else {}
    
    def get_result(self):
        """Get result as dict."""
        if isinstance(self.result, dict):
            return self.result
        return json.loads(self.result) if isinstance(self.result, str) else {}


class ToolSession(models.Model):
    """
    Session for managing multiple tool calls.
    
    Groups related tool calls together for better organization.
    """
    
    SESSION_TYPES = [
        ('conversation', 'Conversation'),
        ('workflow', 'Workflow'),
        ('batch', 'Batch Processing'),
        ('interactive', 'Interactive'),
    ]
    
    # Session information
    session_id = models.CharField(max_length=255, unique=True)
    session_type = models.CharField(max_length=20, choices=SESSION_TYPES, default='conversation')
    title = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    
    # Configuration
    max_tool_calls = models.IntegerField(default=10, help_text="Maximum tool calls per session")
    timeout_seconds = models.IntegerField(default=300, help_text="Session timeout in seconds")
    
    # Statistics
    tool_call_count = models.IntegerField(default=0)
    successful_calls = models.IntegerField(default=0)
    failed_calls = models.IntegerField(default=0)
    total_execution_time = models.FloatField(default=0.0)
    
    # Status
    is_active = models.BooleanField(default=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    # User and context
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    conversation_id = models.IntegerField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Tool Session: {self.session_id}"
    
    @property
    def duration(self):
        """Calculate session duration."""
        if self.started_at and self.ended_at:
            return (self.ended_at - self.started_at).total_seconds()
        return None
    
    @property
    def success_rate(self):
        """Calculate success rate percentage."""
        if self.tool_call_count == 0:
            return 0
        return round((self.successful_calls / self.tool_call_count) * 100, 2)
    
    def get_tool_calls(self):
        """Get all tool calls in this session."""
        return self.tool_calls.all().order_by('created_at')
    
    def update_statistics(self):
        """Update session statistics."""
        calls = self.tool_calls.all()
        self.tool_call_count = calls.count()
        self.successful_calls = calls.filter(status='completed').count()
        self.failed_calls = calls.filter(status='failed').count()
        self.total_execution_time = sum(call.execution_time or 0 for call in calls)
        self.save(update_fields=['tool_call_count', 'successful_calls', 'failed_calls', 'total_execution_time'])


class ToolResult(models.Model):
    """
    Detailed results from tool executions.
    
    Stores comprehensive information about tool call results.
    """
    
    RESULT_TYPES = [
        ('success', 'Success'),
        ('error', 'Error'),
        ('partial', 'Partial Success'),
        ('timeout', 'Timeout'),
    ]
    
    # Reference to tool call
    tool_call = models.OneToOneField(ToolCall, on_delete=models.CASCADE, related_name='detailed_result')
    
    # Result information
    result_type = models.CharField(max_length=20, choices=RESULT_TYPES)
    data = models.JSONField(default=dict, encoder=DjangoJSONEncoder, help_text="Result data")
    
    # Performance metrics
    memory_usage = models.FloatField(null=True, blank=True, help_text="Memory usage in MB")
    cpu_usage = models.FloatField(null=True, blank=True, help_text="CPU usage percentage")
    
    # Validation
    is_valid = models.BooleanField(default=True)
    validation_errors = models.JSONField(default=list, encoder=DjangoJSONEncoder)
    
    # Metadata
    output_size = models.IntegerField(null=True, blank=True, help_text="Output size in bytes")
    format_type = models.CharField(max_length=50, blank=True, help_text="Output format type")
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Result for {self.tool_call}"
    
    def get_data(self):
        """Get result data as dict."""
        if isinstance(self.data, dict):
            return self.data
        return json.loads(self.data) if isinstance(self.data, str) else {}
    
    def get_validation_errors(self):
        """Get validation errors as list."""
        if isinstance(self.validation_errors, list):
            return self.validation_errors
        return json.loads(self.validation_errors) if isinstance(self.validation_errors, str) else []


class ToolPermission(models.Model):
    """
    Permissions for tool access.
    
    Controls which users can access which tools.
    """
    
    PERMISSION_TYPES = [
        ('read', 'Read'),
        ('execute', 'Execute'),
        ('admin', 'Admin'),
    ]
    
    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name='permissions')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tool_permissions')
    permission_type = models.CharField(max_length=20, choices=PERMISSION_TYPES)
    
    # Scope
    is_global = models.BooleanField(default=False, help_text="Apply to all sessions")
    session_scope = models.CharField(max_length=255, blank=True, help_text="Specific session scope")
    
    # Constraints
    max_calls_per_hour = models.IntegerField(null=True, blank=True)
    max_calls_per_day = models.IntegerField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['tool', 'user', 'permission_type']
        ordering = ['tool', 'user']
    
    def __str__(self):
        return f"{self.user.username} - {self.tool.name} ({self.permission_type})"
    
    @property
    def is_expired(self):
        """Check if permission is expired."""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False 