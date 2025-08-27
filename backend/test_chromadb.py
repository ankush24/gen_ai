#!/usr/bin/env python
"""
Test script to verify ChromaDB integration.
Run this script to test if ChromaDB is working properly.
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from rag.services import RAGService
from documents.models import DocumentChunk


def test_chromadb_integration():
    """Test ChromaDB integration"""
    print("🔍 Testing ChromaDB Integration...")
    print("=" * 50)
    
    # Initialize RAG service
    rag_service = RAGService()
    
    # Check ChromaDB status
    status = rag_service.get_chromadb_status()
    print(f"ChromaDB Available: {status['available']}")
    print(f"ChromaDB Initialized: {status['initialized']}")
    print(f"Collection Name: {status['collection_name']}")
    print(f"Collection Count: {status['collection_count']}")
    print(f"Database Chunks: {status['database_chunks']}")
    print(f"Database Embeddings: {status['database_embeddings']}")
    print()
    
    if not status['available']:
        print("❌ ChromaDB is not available. Please install chromadb.")
        return False
    
    if not status['initialized']:
        print("❌ ChromaDB is not initialized.")
        return False
    
    # Test embedding generation
    print("🧠 Testing embedding generation...")
    test_text = "This is a test document about Ankush Gupta's skills and experience."
    embedding = rag_service.embed_text(test_text)
    
    if embedding:
        print(f"✅ Embedding generated successfully. Dimensions: {len(embedding)}")
    else:
        print("❌ Failed to generate embedding.")
        return False
    
    # Test semantic search if we have data
    if status['collection_count'] > 0:
        print("\n🔍 Testing semantic search...")
        results = rag_service.search_documents("ankush skills", limit=3)
        
        if results:
            print(f"✅ Semantic search returned {len(results)} results")
            for i, result in enumerate(results[:2]):
                print(f"  Result {i+1}: {result['document_title']} (Score: {result['score']:.3f})")
        else:
            print("❌ Semantic search returned no results")
    else:
        print("\n⚠️  No data in ChromaDB. Run 'python manage.py populate_chromadb' to populate with existing data.")
    
    print("\n✅ ChromaDB integration test completed!")
    return True


def test_populate_chromadb():
    """Test populating ChromaDB with existing data"""
    print("\n📦 Testing ChromaDB population...")
    print("=" * 50)
    
    rag_service = RAGService()
    
    # Check if we have chunks with embeddings
    chunks_with_embeddings = DocumentChunk.objects.filter(embedding__isnull=False)
    print(f"Chunks with embeddings in database: {chunks_with_embeddings.count()}")
    
    if chunks_with_embeddings.exists():
        print("Populating ChromaDB with existing embeddings...")
        success = rag_service.populate_chromadb_from_database()
        
        if success:
            print("✅ Successfully populated ChromaDB!")
            
            # Check status again
            status = rag_service.get_chromadb_status()
            print(f"ChromaDB collection count: {status['collection_count']}")
        else:
            print("❌ Failed to populate ChromaDB.")
    else:
        print("⚠️  No chunks with embeddings found. Process some documents first.")


if __name__ == "__main__":
    print("🚀 ChromaDB Integration Test")
    print("=" * 50)
    
    # Test basic integration
    success = test_chromadb_integration()
    
    if success:
        # Test population
        test_populate_chromadb()
    
    print("\n🎉 Test completed!") 