from rest_framework import serializers
from .models import Tool, ToolCall, ToolSession, ToolResult, ToolPermission


class ToolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tool
        fields = '__all__'


class ToolCallSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToolCall
        fields = '__all__'


class ToolSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToolSession
        fields = '__all__'


class ToolResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToolResult
        fields = '__all__'


class ToolPermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToolPermission
        fields = '__all__' 