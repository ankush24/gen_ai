from rest_framework import serializers
from .models import VectorStore, Embedding, SearchQuery, RAGSession, RAGMessage, EmbeddingModel


class VectorStoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = VectorStore
        fields = '__all__'


class EmbeddingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Embedding
        fields = '__all__'


class SearchQuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchQuery
        fields = '__all__'


class RAGSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RAGSession
        fields = '__all__'


class RAGMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = RAGMessage
        fields = '__all__'


class EmbeddingModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmbeddingModel
        fields = '__all__' 