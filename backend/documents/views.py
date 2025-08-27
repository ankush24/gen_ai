from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.http import JsonResponse
from .models import Document, DocumentChunk, DocumentCollection
from .serializers import DocumentSerializer, DocumentChunkSerializer, DocumentCollectionSerializer
from rag.services import DocumentProcessingService


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    parser_classes = (MultiPartParser, FormParser)

    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        """Process a document to extract text and create chunks"""
        document = self.get_object()
        try:
            # Placeholder for document processing logic
            document.status = 'processed'
            document.save()
            return Response({'status': 'Document processed successfully'})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DocumentCollectionViewSet(viewsets.ModelViewSet):
    queryset = DocumentCollection.objects.all()
    serializer_class = DocumentCollectionSerializer


class DocumentUploadView(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    parser_classes = (MultiPartParser, FormParser)

    def create(self, request, *args, **kwargs):
        """Handle document upload"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProcessDocumentView(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer

    def retrieve(self, request, pk=None):
        """Process a specific document"""
        document = self.get_object()
        try:
            processing_service = DocumentProcessingService()
            success = processing_service.process_document(document)
            
            if success:
                return Response({'status': 'Document processed successfully'})
            else:
                return Response({'error': 'Document processing failed'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST) 