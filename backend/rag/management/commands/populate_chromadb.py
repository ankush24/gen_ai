"""
Django management command to populate ChromaDB with existing embeddings.

Usage:
    python manage.py populate_chromadb
"""

from django.core.management.base import BaseCommand
from rag.services import RAGService


class Command(BaseCommand):
    help = 'Populate ChromaDB collection with existing embeddings from database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force recreation of ChromaDB collection',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Starting ChromaDB population...')
        )
        
        try:
            # Initialize RAG service
            rag_service = RAGService()
            
            if not rag_service.collection:
                self.stdout.write(
                    self.style.ERROR('ChromaDB not available. Please check installation.')
                )
                return
            
            # Populate ChromaDB
            success = rag_service.populate_chromadb_from_database()
            
            if success:
                self.stdout.write(
                    self.style.SUCCESS('Successfully populated ChromaDB with existing embeddings!')
                )
            else:
                self.stdout.write(
                    self.style.ERROR('Failed to populate ChromaDB.')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error: {str(e)}')
            ) 