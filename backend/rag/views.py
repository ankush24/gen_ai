from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import JsonResponse
from .models import VectorStore, Embedding, SearchQuery, RAGSession, RAGMessage, EmbeddingModel
from .serializers import (
    VectorStoreSerializer, EmbeddingSerializer, SearchQuerySerializer,
    RAGSessionSerializer, RAGMessageSerializer, EmbeddingModelSerializer
)
from .services import RAGService, DocumentProcessingService


class VectorStoreViewSet(viewsets.ModelViewSet):
    queryset = VectorStore.objects.all()
    serializer_class = VectorStoreSerializer


class EmbeddingViewSet(viewsets.ModelViewSet):
    queryset = Embedding.objects.all()
    serializer_class = EmbeddingSerializer


class SearchQueryViewSet(viewsets.ModelViewSet):
    queryset = SearchQuery.objects.all()
    serializer_class = SearchQuerySerializer


class RAGSessionViewSet(viewsets.ModelViewSet):
    queryset = RAGSession.objects.all()
    serializer_class = RAGSessionSerializer


class SemanticSearchView(viewsets.ModelViewSet):
    queryset = SearchQuery.objects.all()
    serializer_class = SearchQuerySerializer

    def create(self, request, *args, **kwargs):
        """Perform semantic search"""
        query = request.data.get('query', '')
        limit = request.data.get('limit', 5)
        
        try:
            rag_service = RAGService()
            results = rag_service.search_documents(query, limit=limit)
            return Response({'query': query, 'results': results}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def debug_chunks(self, request):
        """Debug endpoint to check document chunks"""
        from documents.models import DocumentChunk
        from django.db.models import Q
        
        chunks = DocumentChunk.objects.all()[:10]
        chunk_data = []
        
        # Test direct database queries
        direct_ankush = DocumentChunk.objects.filter(content__icontains='ankush').count()
        direct_ankush_lower = DocumentChunk.objects.filter(content__icontains='ankush').count()
        
        for chunk in chunks:
            # Test search on this chunk
            test_query = "ankush"
            contains_ankush = test_query.lower() in chunk.content.lower()
            
            chunk_data.append({
                'id': chunk.id,
                'document_title': chunk.document.title,
                'content_preview': chunk.content[:200] + '...' if len(chunk.content) > 200 else chunk.content,
                'chunk_index': chunk.chunk_index,
                'has_embedding': chunk.has_embedding,
                'contains_ankush': contains_ankush,
                'content_length': len(chunk.content)
            })
        
        return Response({
            'total_chunks': DocumentChunk.objects.count(),
            'direct_ankush_count': direct_ankush,
            'direct_ankush_lower_count': direct_ankush_lower,
            'chunks': chunk_data
        })
    
    @action(detail=False, methods=['get'])
    def chromadb_status(self, request):
        """Check ChromaDB status and collection information"""
        try:
            rag_service = RAGService()
            status = rag_service.get_chromadb_status()
            return Response(status, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class RAGChatView(viewsets.ModelViewSet):
    queryset = RAGSession.objects.all()
    serializer_class = RAGSessionSerializer

    def create(self, request, *args, **kwargs):
        """Handle RAG chat conversation"""
        message = request.data.get('message', '')
        use_rag = request.data.get('use_rag', True)
        
        try:
            rag_service = RAGService()
            response_text = rag_service.get_rag_response(message, use_rag=use_rag)
            
            response_data = {
                'message': message,
                'response': response_text,
                'use_rag': use_rag
            }
            
            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class EmbedTextView(viewsets.ModelViewSet):
    queryset = Embedding.objects.all()
    serializer_class = EmbeddingSerializer

    def create(self, request, *args, **kwargs):
        """Embed text and return vector"""
        text = request.data.get('text', '')
        try:
            # Placeholder for text embedding logic
            embedding = {'text': text, 'vector': [0.1, 0.2, 0.3]}  # Placeholder vector
            return Response(embedding, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST) 