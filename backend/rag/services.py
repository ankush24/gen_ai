"""
RAG (Retrieval-Augmented Generation) services.

This module provides services for:
- Document search and retrieval
- Text embedding
- RAG-powered chat responses
"""

import os
import json
from typing import List, Dict, Any, Optional
from django.conf import settings
from django.db.models import Q
from documents.models import Document, DocumentChunk
from .models import SearchQuery, RAGSession, RAGMessage, VectorStore
from chat.services import OpenAIService

# ChromaDB Integration
try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("Warning: ChromaDB not available. Falling back to text-based search.")


class RAGService:
    """
    Service for RAG operations including search, embedding, and chat.
    """
    
    def __init__(self):
        self.openai_service = OpenAIService()
        self.chroma_client = None
        self.collection = None
        self._initialize_chromadb()
    
    def _initialize_chromadb(self):
        """Initialize ChromaDB client and collection."""
        if not CHROMADB_AVAILABLE:
            return
        
        try:
            # Initialize ChromaDB client with persistent storage
            self.chroma_client = chromadb.PersistentClient(
                path=settings.CHROMA_DB_PATH
            )
            
            # Get or create collection
            try:
                self.collection = self.chroma_client.get_collection("document_chunks")
            except:
                self.collection = self.chroma_client.create_collection(
                    name="document_chunks",
                    metadata={"description": "Document chunks for RAG search"}
                )
            
            print(f"ChromaDB initialized successfully. Collection: {self.collection.name}")
            
        except Exception as e:
            print(f"Error initializing ChromaDB: {e}")
            self.chroma_client = None
            self.collection = None
    
    def search_documents(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for relevant document chunks based on query using semantic search.
        
        Args:
            query: Search query
            limit: Maximum number of results to return
            
        Returns:
            List of relevant document chunks with metadata
        """
        # Try ChromaDB semantic search first
        if self.collection and CHROMADB_AVAILABLE:
            try:
                return self._chromadb_semantic_search(query, limit)
            except Exception as e:
                print(f"ChromaDB search failed: {e}. Falling back to text search.")
        
        # Fallback to text-based search
        return self._fallback_text_search(query, limit)
    
    def _chromadb_semantic_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """
        Perform semantic search using ChromaDB.
        
        Args:
            query: Search query
            limit: Maximum number of results to return
            
        Returns:
            List of relevant document chunks with metadata
        """
        try:
            # Generate embedding for the query
            query_embedding = self.embed_text(query)
            
            if not query_embedding:
                print("Failed to generate query embedding. Falling back to text search.")
                return self._fallback_text_search(query, limit)
            
            # Search in ChromaDB collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                include=['metadatas', 'documents', 'distances']
            )
            
            # Process results
            search_results = []
            if results['ids'] and results['ids'][0]:
                for i, chunk_id in enumerate(results['ids'][0]):
                    try:
                        # Get chunk from database
                        chunk = DocumentChunk.objects.get(id=int(chunk_id))
                        
                        # Calculate similarity score (convert distance to similarity)
                        distance = results['distances'][0][i]
                        similarity_score = 1.0 - distance  # Convert distance to similarity
                        
                        search_results.append({
                            'chunk_id': chunk.id,
                            'document_title': chunk.document.title,
                            'content': chunk.content,
                            'score': similarity_score,
                            'page_number': chunk.page_number,
                            'chunk_index': chunk.chunk_index
                        })
                    except DocumentChunk.DoesNotExist:
                        print(f"Chunk {chunk_id} not found in database")
                        continue
            
            # Log the search query
            vector_store, created = VectorStore.objects.get_or_create(
                name='default',
                defaults={
                    'store_type': 'chroma',
                    'description': 'Default vector store'
                }
            )
            
            SearchQuery.objects.create(
                query_text=query,
                total_results=len(search_results),
                results=search_results,
                vector_store=vector_store
            )
            
            return search_results
            
        except Exception as e:
            print(f"Error in ChromaDB semantic search: {e}")
            return self._fallback_text_search(query, limit)
    
    def _fallback_text_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """
        Fallback to text-based search when ChromaDB is not available.
        This is the original text search implementation.
        """
        try:
            # Extract key terms from the query for better search
            import re
            
            # Remove common question words and punctuation
            question_words = ['what', 'where', 'when', 'who', 'why', 'how', 'which', 'is', 'are', 'was', 'were', 'did', 'do', 'does', 'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
            query_lower = query.lower()
            
            # Remove punctuation and split into words
            words = re.findall(r'\b\w+\b', query_lower)
            
            # Filter out question words and short words
            key_terms = [word for word in words if word not in question_words and len(word) > 2]
            
            # Search for key terms
            all_chunks = set()
            for term in key_terms:
                term_chunks = DocumentChunk.objects.filter(
                    content__icontains=term
                ).select_related('document')
                all_chunks.update(term_chunks)
            
            # If no results with key terms, try the original query
            if not all_chunks:
                chunks = DocumentChunk.objects.filter(
                    content__icontains=query
                ).select_related('document')[:limit]
            else:
                # Convert set back to queryset-like list
                chunks = list(all_chunks)[:limit]
            
            results = []
            for chunk in chunks:
                results.append({
                    'chunk_id': chunk.id,
                    'document_title': chunk.document.title,
                    'content': chunk.content,
                    'score': 0.8,  # Placeholder similarity score
                    'page_number': chunk.page_number,
                    'chunk_index': chunk.chunk_index
                })
            
            # Log the search query
            vector_store, created = VectorStore.objects.get_or_create(
                name='default',
                defaults={
                    'store_type': 'chroma',
                    'description': 'Default vector store'
                }
            )
            
            SearchQuery.objects.create(
                query_text=query,
                total_results=len(results),
                results=results,
                vector_store=vector_store
            )
            
            return results
            
        except Exception as e:
            print(f"Error in fallback text search: {e}")
            return []
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embeddings for text using OpenAI.
        
        Args:
            text: Text to embed
            
        Returns:
            List of embedding values
        """
        try:
            # Use OpenAI's text-embedding-ada-002 model
            response = self.openai_service.client.embeddings.create(
                model="text-embedding-ada-002",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return []
    
    def add_chunk_to_chromadb(self, chunk: DocumentChunk, embedding: List[float]) -> bool:
        """
        Add a document chunk and its embedding to ChromaDB.
        
        Args:
            chunk: DocumentChunk object
            embedding: Vector embedding for the chunk
            
        Returns:
            True if successful, False otherwise
        """
        if not self.collection or not CHROMADB_AVAILABLE:
            return False
        
        try:
            # Add to ChromaDB collection
            self.collection.add(
                embeddings=[embedding],
                documents=[chunk.content],
                metadatas=[{
                    'chunk_id': str(chunk.id),
                    'document_id': str(chunk.document.id),
                    'document_title': chunk.document.title,
                    'chunk_index': chunk.chunk_index,
                    'page_number': chunk.page_number or 0
                }],
                ids=[str(chunk.id)]
            )
            
            print(f"Added chunk {chunk.id} to ChromaDB collection")
            return True
            
        except Exception as e:
            print(f"Error adding chunk to ChromaDB: {e}")
            return False
    
    def update_chromadb_collection(self, chunks: List[DocumentChunk]) -> bool:
        """
        Update ChromaDB collection with new chunks.
        
        Args:
            chunks: List of DocumentChunk objects
            
        Returns:
            True if successful, False otherwise
        """
        if not self.collection or not CHROMADB_AVAILABLE:
            return False
        
        try:
            # Prepare data for batch insertion
            embeddings = []
            documents = []
            metadatas = []
            ids = []
            
            for chunk in chunks:
                if chunk.embedding:
                    embeddings.append(chunk.embedding)
                    documents.append(chunk.content)
                    metadatas.append({
                        'chunk_id': str(chunk.id),
                        'document_id': str(chunk.document.id),
                        'document_title': chunk.document.title,
                        'chunk_index': chunk.chunk_index,
                        'page_number': chunk.page_number or 0
                    })
                    ids.append(str(chunk.id))
            
            if embeddings:
                # Add to ChromaDB collection
                self.collection.add(
                    embeddings=embeddings,
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
                
                print(f"Added {len(embeddings)} chunks to ChromaDB collection")
                return True
            
            return False
            
        except Exception as e:
            print(f"Error updating ChromaDB collection: {e}")
            return False
    
    def populate_chromadb_from_database(self) -> bool:
        """
        Populate ChromaDB collection with existing embeddings from database.
        This is useful for documents that were processed before ChromaDB integration.
        
        Returns:
            True if successful, False otherwise
        """
        if not self.collection or not CHROMADB_AVAILABLE:
            return False
        
        try:
            # Get all chunks with embeddings
            chunks_with_embeddings = DocumentChunk.objects.filter(
                embedding__isnull=False
            ).select_related('document')
            
            if not chunks_with_embeddings.exists():
                print("No chunks with embeddings found in database")
                return True
            
            # Clear existing collection
            try:
                self.chroma_client.delete_collection("document_chunks")
                self.collection = self.chroma_client.create_collection(
                    name="document_chunks",
                    metadata={"description": "Document chunks for RAG search"}
                )
            except:
                pass
            
            # Add all chunks to ChromaDB
            success = self.update_chromadb_collection(chunks_with_embeddings)
            
            if success:
                print(f"Successfully populated ChromaDB with {chunks_with_embeddings.count()} chunks")
            
            return success
            
        except Exception as e:
            print(f"Error populating ChromaDB from database: {e}")
            return False
    
    def get_chromadb_status(self) -> Dict[str, Any]:
        """
        Get ChromaDB status and collection information.
        
        Returns:
            Dictionary with ChromaDB status information
        """
        status = {
            'available': CHROMADB_AVAILABLE,
            'initialized': False,
            'collection_name': None,
            'collection_count': 0,
            'database_chunks': 0,
            'database_embeddings': 0
        }
        
        if not CHROMADB_AVAILABLE:
            return status
        
        try:
            # Check if ChromaDB is initialized
            if self.collection:
                status['initialized'] = True
                status['collection_name'] = self.collection.name
                
                # Get collection count
                try:
                    count = self.collection.count()
                    status['collection_count'] = count
                except:
                    status['collection_count'] = 0
            
            # Get database statistics
            status['database_chunks'] = DocumentChunk.objects.count()
            status['database_embeddings'] = DocumentChunk.objects.filter(
                embedding__isnull=False
            ).count()
            
        except Exception as e:
            print(f"Error getting ChromaDB status: {e}")
        
        return status
    
    def get_rag_response(self, message: str, use_rag: bool = True) -> str:
        """
        Generate RAG-powered response using document context.
        
        Args:
            message: User message
            use_rag: Whether to use RAG (if False, uses regular chat)
            
        Returns:
            AI response with context from documents
        """
        try:
            if not use_rag:
                # Use regular chat without RAG
                messages = [{"role": "user", "content": message}]
                response = self.openai_service.create_chat_completion(messages)
                return response.choices[0].message.content
            
            # Search for relevant documents
            search_results = self.search_documents(message, limit=3)
            
            if not search_results:
                # No relevant documents found, use regular chat
                messages = [{"role": "user", "content": f"I don't have specific information about that in my documents. Here's what I can tell you: {message}"}]
                response = self.openai_service.create_chat_completion(messages)
                return response.choices[0].message.content
            
            # Build context from search results
            context = self._build_context(search_results)
            
            # Create RAG prompt
            rag_prompt = self._create_rag_prompt(message, context)
            
            # Get response from OpenAI
            messages = [{"role": "user", "content": rag_prompt}]
            response = self.openai_service.create_chat_completion(messages)
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error in RAG response generation: {e}")
            return f"I encountered an error while processing your request: {str(e)}"
    
    def _build_context(self, search_results: List[Dict[str, Any]]) -> str:
        """
        Build context string from search results.
        
        Args:
            search_results: List of search results
            
        Returns:
            Formatted context string
        """
        context_parts = []
        for i, result in enumerate(search_results, 1):
            context_parts.append(
                f"Document {i}: {result['document_title']}\n"
                f"Content: {result['content'][:1000]}...\n"
            )
        
        return "\n".join(context_parts)
    
    def _create_rag_prompt(self, message: str, context: str) -> str:
        """
        Create RAG prompt with context.
        
        Args:
            message: User message
            context: Document context
            
        Returns:
            Formatted RAG prompt
        """
        return f"""You are a helpful AI assistant with access to the following document information about Ankush Gupta:

{context}

Based on the above document context, please answer the following question about Ankush Gupta. Be specific and extract the exact information from the documents. If the information is not available in the documents, say so clearly.

Question: {message}

Answer:"""
    
    def create_rag_session(self, user_id: Optional[int] = None) -> RAGSession:
        """
        Create a new RAG session.
        
        Args:
            user_id: Optional user ID
            
        Returns:
            Created RAG session
        """
        return RAGSession.objects.create(user_id=user_id)
    
    def add_message_to_session(self, session: RAGSession, message: str, response: str, is_user: bool = True):
        """
        Add message to RAG session.
        
        Args:
            session: RAG session
            message: Message content
            response: AI response (if not user message)
            is_user: Whether this is a user message
        """
        RAGMessage.objects.create(
            session=session,
            message=message,
            response=response if not is_user else "",
            is_user=is_user
        )


class DocumentProcessingService:
    """
    Service for processing documents and creating chunks.
    """
    
    def __init__(self):
        self.rag_service = RAGService()
    
    def process_document(self, document: Document) -> bool:
        """
        Process a document to extract text and create chunks.
        
        Args:
            document: Document to process
            
        Returns:
            True if processing successful, False otherwise
        """
        try:
            # Update document status
            document.status = 'processing'
            document.save()
            
            # Delete existing chunks if any
            document.chunks.all().delete()
            
            # Extract text from document
            text_content = self._extract_text(document)
            
            if not text_content:
                document.status = 'failed'
                document.processing_error = "Could not extract text from document"
                document.save()
                return False
            
            # Create chunks
            chunks = self._create_chunks(text_content, document)
            
            # Generate embeddings for chunks
            self._generate_embeddings(chunks)
            
            # Update document status
            document.status = 'processed'
            document.save()
            
            return True
            
        except Exception as e:
            document.status = 'failed'
            document.processing_error = str(e)
            document.save()
            return False
    
    def _extract_text(self, document: Document) -> str:
        """
        Extract text from document based on file type.
        
        Args:
            document: Document to extract text from
            
        Returns:
            Extracted text content
        """
        try:
            file_path = document.file.path
            
            if document.document_type == 'txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            
            elif document.document_type == 'pdf':
                import PyPDF2
                text_content = ""
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        text_content += page.extract_text() + "\n"
                return text_content
            
            elif document.document_type == 'docx':
                # For now, return placeholder text
                # In production, use python-docx
                return f"Word document content from {document.title}"
            
            else:
                return f"Content from {document.title}"
                
        except Exception as e:
            print(f"Error extracting text: {e}")
            return ""
    
    def _create_chunks(self, text: str, document: Document, chunk_size: int = 1000) -> List[DocumentChunk]:
        """
        Create text chunks from document content.
        
        Args:
            text: Full text content
            document: Document object
            chunk_size: Size of each chunk in characters
            
        Returns:
            List of created document chunks
        """
        chunks = []
        words = text.split()
        current_chunk = []
        current_size = 0
        
        for word in words:
            current_chunk.append(word)
            current_size += len(word) + 1  # +1 for space
            
            if current_size >= chunk_size:
                chunk_text = " ".join(current_chunk)
                chunk = DocumentChunk.objects.create(
                    document=document,
                    chunk_index=len(chunks),
                    content=chunk_text
                )
                chunks.append(chunk)
                
                current_chunk = []
                current_size = 0
        
        # Add remaining text as final chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunk = DocumentChunk.objects.create(
                document=document,
                chunk_index=len(chunks),
                content=chunk_text
            )
            chunks.append(chunk)
        
        return chunks
    
    def _generate_embeddings(self, chunks: List[DocumentChunk]):
        """
        Generate embeddings for document chunks and store in both database and ChromaDB.
        
        Args:
            chunks: List of document chunks
        """
        # Generate embeddings and store in database
        for chunk in chunks:
            try:
                embedding = self.rag_service.embed_text(chunk.content)
                if embedding:
                    chunk.embedding = embedding
                    chunk.embedding_model = "text-embedding-ada-002"
                    chunk.save()
                    
                    # Also add to ChromaDB for semantic search
                    self.rag_service.add_chunk_to_chromadb(chunk, embedding)
                    
            except Exception as e:
                print(f"Error generating embedding for chunk {chunk.id}: {e}")
        
        # Alternative: Batch update ChromaDB collection
        # self.rag_service.update_chromadb_collection(chunks) 