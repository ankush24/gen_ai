# ChromaDB Integration Documentation

## Overview

This document explains the ChromaDB integration implemented in the RAG system. ChromaDB is used as a vector database to store document embeddings and enable semantic search capabilities.

## Architecture

### Current Implementation

```
User Query → Query Embedding → ChromaDB Similarity Search → Context → GPT → Response
```

### Components

1. **ChromaDB Client**: Persistent client that stores embeddings in `backend/chroma_db/`
2. **Collection**: Named "document_chunks" that stores all document embeddings
3. **Fallback System**: Text-based search when ChromaDB is unavailable
4. **Hybrid Storage**: Embeddings stored in both Django database and ChromaDB

## Implementation Details

### 1. ChromaDB Initialization

```python
# backend/rag/services.py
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
    except Exception as e:
        print(f"Error initializing ChromaDB: {e}")
```

### 2. Semantic Search Implementation

```python
def _chromadb_semantic_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
    """Perform semantic search using ChromaDB."""
    try:
        # Generate embedding for the query
        query_embedding = self.embed_text(query)
        
        # Search in ChromaDB collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            include=['metadatas', 'documents', 'distances']
        )
        
        # Process results and convert distances to similarity scores
        search_results = []
        for i, chunk_id in enumerate(results['ids'][0]):
            distance = results['distances'][0][i]
            similarity_score = 1.0 - distance  # Convert distance to similarity
            
            # Get chunk from database
            chunk = DocumentChunk.objects.get(id=int(chunk_id))
            
            search_results.append({
                'chunk_id': chunk.id,
                'document_title': chunk.document.title,
                'content': chunk.content,
                'score': similarity_score,
                'page_number': chunk.page_number,
                'chunk_index': chunk.chunk_index
            })
        
        return search_results
    except Exception as e:
        return self._fallback_text_search(query, limit)
```

### 3. Fallback Text Search

The original text-based search is preserved as a fallback:

```python
def _fallback_text_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
    """Fallback to text-based search when ChromaDB is not available."""
    # Extract key terms from query
    # Search using content__icontains
    # Return results with placeholder similarity scores
```

### 4. Document Processing Integration

When documents are processed, embeddings are stored in both systems:

```python
def _generate_embeddings(self, chunks: List[DocumentChunk]):
    """Generate embeddings and store in both database and ChromaDB."""
    for chunk in chunks:
        embedding = self.rag_service.embed_text(chunk.content)
        if embedding:
            # Store in Django database
            chunk.embedding = embedding
            chunk.embedding_model = "text-embedding-ada-002"
            chunk.save()
            
            # Store in ChromaDB
            self.rag_service.add_chunk_to_chromadb(chunk, embedding)
```

## Configuration

### Environment Variables

```bash
# backend/.env
CHROMA_DB_PATH=./chroma_db
```

### Settings

```python
# backend/core/settings.py
CHROMA_DB_PATH = config('CHROMA_DB_PATH', default=os.path.join(BASE_DIR, 'chroma_db'))
```

### Dependencies

```txt
# backend/requirements.txt
chromadb==0.4.22
```

## Usage

### 1. Check ChromaDB Status

```bash
# API endpoint
curl http://localhost:8000/api/rag/chromadb-status/

# Management command
python manage.py populate_chromadb
```

### 2. Populate ChromaDB with Existing Data

```bash
python manage.py populate_chromadb
```

### 3. Test Integration

```bash
python test_chromadb.py
```

## API Endpoints

### ChromaDB Status

**GET** `/api/rag/chromadb-status/`

Returns ChromaDB status information:

```json
{
    "available": true,
    "initialized": true,
    "collection_name": "document_chunks",
    "collection_count": 150,
    "database_chunks": 200,
    "database_embeddings": 150
}
```

### RAG Chat (Enhanced)

**POST** `/api/rag/chat/`

Now uses semantic search when ChromaDB is available:

```json
{
    "message": "What are Ankush's skills?",
    "use_rag": true
}
```

## Management Commands

### Populate ChromaDB

```bash
python manage.py populate_chromadb
```

This command:
1. Finds all chunks with embeddings in the database
2. Clears the existing ChromaDB collection
3. Adds all embeddings to ChromaDB
4. Reports success/failure

## Error Handling

### Graceful Degradation

The system gracefully falls back to text search when:

1. ChromaDB is not installed
2. ChromaDB initialization fails
3. Semantic search fails
4. No embeddings are found

### Error Logging

All ChromaDB errors are logged with descriptive messages:

```python
print(f"Error initializing ChromaDB: {e}")
print(f"ChromaDB search failed: {e}. Falling back to text search.")
print(f"Error adding chunk to ChromaDB: {e}")
```

## Performance Considerations

### Embedding Storage

- **Django Database**: Used for persistence and metadata
- **ChromaDB**: Used for fast similarity search
- **Hybrid Approach**: Ensures data availability even if ChromaDB fails

### Search Performance

- **Semantic Search**: O(log n) complexity for similarity search
- **Text Search**: O(n) complexity for keyword matching
- **Fallback**: Automatic when semantic search is unavailable

## Troubleshooting

### Common Issues

1. **ChromaDB not available**
   - Install: `pip install chromadb==0.4.22`
   - Check import: `import chromadb`

2. **Collection not found**
   - Run: `python manage.py populate_chromadb`
   - Check permissions on `backend/chroma_db/`

3. **Embeddings not generated**
   - Verify OpenAI API key
   - Check document processing status

4. **Search returning no results**
   - Verify ChromaDB has data: `/api/rag/chromadb-status/`
   - Check if documents were processed with embeddings

### Debug Commands

```bash
# Check ChromaDB status
curl http://localhost:8000/api/rag/chromadb-status/

# Test integration
python test_chromadb.py

# Populate ChromaDB
python manage.py populate_chromadb

# Check Django chunks
python manage.py shell
>>> from documents.models import DocumentChunk
>>> DocumentChunk.objects.filter(embedding__isnull=False).count()
```

## Migration from Text Search

### Before (Text Search)
```python
# Simple keyword matching
chunks = DocumentChunk.objects.filter(content__icontains=query)
```

### After (Semantic Search)
```python
# Vector similarity search
results = self.collection.query(
    query_embeddings=[query_embedding],
    n_results=limit
)
```

### Benefits

1. **Semantic Understanding**: Finds related concepts, not just keywords
2. **Better Relevance**: Similarity scores based on meaning
3. **Improved Accuracy**: Context-aware search results
4. **Scalability**: Efficient vector search for large datasets

## Future Enhancements

1. **Multiple Collections**: Separate collections for different document types
2. **Advanced Metadata**: Rich metadata for better filtering
3. **Caching**: Redis caching for frequently accessed embeddings
4. **Batch Operations**: Optimized batch processing for large datasets
5. **Alternative Vector DBs**: Support for Pinecone, Weaviate, etc.

## Conclusion

The ChromaDB integration provides a robust semantic search capability while maintaining backward compatibility with text-based search. The hybrid approach ensures the system remains functional even when ChromaDB is unavailable, making it suitable for production environments. 