# RAG (Retrieval-Augmented Generation) Process Documentation

## Table of Contents
1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Detailed Process Flow](#detailed-process-flow)
4. [Component Breakdown](#component-breakdown)
5. [Data Models](#data-models)
6. [API Endpoints](#api-endpoints)
7. [Current Implementation Status](#current-implementation-status)
8. [Example Workflow](#example-workflow)

## Overview

The RAG system in this codebase implements Retrieval-Augmented Generation, which combines document retrieval with AI-powered response generation. The system processes uploaded documents, creates searchable chunks with embeddings, and uses semantic search to find relevant information for user queries.

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   External      │
│   (React)       │    │   (Django)      │    │   Services      │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ • Document      │◄──►│ • Document      │◄──►│ • OpenAI API    │
│   Upload        │    │   Processing    │    │   (Embeddings)  │
│ • Chat          │    │ • RAG Service   │    │ • OpenAI API    │
│   Interface     │    │ • Search        │    │   (Chat)        │
│ • Results       │    │ • Vector Store  │    │                 │
│   Display       │    │ • Database      │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Detailed Process Flow

### 1. Document Upload & Processing Flow

```mermaid
graph TD
    A[User Uploads Document] --> B[Document Model Created]
    B --> C[DocumentProcessingService.process_document]
    C --> D[Extract Text from Document]
    D --> E[Create Text Chunks]
    E --> F[Generate Embeddings]
    F --> G[Store in Database]
    G --> H[Document Status: Processed]
    
    D --> D1[PDF: PyPDF2]
    D --> D2[TXT: Direct Read]
    D --> D3[DOCX: Placeholder]
    
    E --> E1[Chunk Size: 1000 chars]
    E --> E2[Word-based splitting]
    E --> E3[DocumentChunk Model]
    
    F --> F1[OpenAI text-embedding-ada-002]
    F --> F2[1536 dimensions]
    F --> F3[Store in chunk.embedding]
```

### 2. RAG Chat Flow

```mermaid
graph TD
    A[User Query] --> B[RAGService.get_rag_response]
    B --> C{use_rag?}
    C -->|No| D[Regular Chat]
    C -->|Yes| E[Search Documents]
    E --> F[search_documents]
    F --> G[Extract Key Terms]
    G --> H[Text-based Search]
    H --> I[Build Context]
    I --> J[Create RAG Prompt]
    J --> K[Send to OpenAI]
    K --> L[Return Response]
    
    G --> G1[Remove question words]
    G --> G2[Filter short words]
    G --> G3[Search for key terms]
    
    H --> H1[DocumentChunk.objects.filter]
    H --> H2[content__icontains]
    H --> H3[Limit: 3 results]
    
    I --> I1[Combine top chunks]
    I --> I2[Format context]
    I --> I3[1000 char preview]
```

### 3. Search Process Flow

```mermaid
graph TD
    A[Search Query] --> B[Extract Key Terms]
    B --> C[Remove Stop Words]
    C --> D[Search for Terms]
    D --> E[Combine Results]
    E --> F[Sort by Relevance]
    F --> G[Return Top Results]
    
    B --> B1[Split into words]
    B --> B2[Remove punctuation]
    B --> B3[Lowercase]
    
    C --> C1[what, where, when, who]
    C --> C2[is, are, was, were]
    C --> C3[the, a, an, and, or]
    
    D --> D1[content__icontains]
    D --> D2[document__title__icontains]
    D --> D3[Union of results]
```

## Component Breakdown

### 1. DocumentProcessingService

**Location**: `backend/rag/services.py`

**Responsibilities**:
- Document text extraction
- Chunk creation
- Embedding generation
- Processing status management

**Key Methods**:
```python
process_document(document) -> bool
_extract_text(document) -> str
_create_chunks(text, document) -> List[DocumentChunk]
_generate_embeddings(chunks) -> None
```

**Process Details**:
1. **Text Extraction**: Uses PyPDF2 for PDFs, direct read for TXT files
2. **Chunking**: Splits text into ~1000 character chunks by words
3. **Embedding**: Generates 1536-dimensional vectors using OpenAI
4. **Storage**: Saves chunks with embeddings to database

### 2. RAGService

**Location**: `backend/rag/services.py`

**Responsibilities**:
- Document search
- Context building
- RAG response generation
- Session management

**Key Methods**:
```python
search_documents(query, limit) -> List[Dict]
get_rag_response(message, use_rag) -> str
_build_context(search_results) -> str
_create_rag_prompt(message, context) -> str
embed_text(text) -> List[float]
```

**Search Strategy**:
1. **Key Term Extraction**: Removes question words and short words
2. **Text Search**: Uses `content__icontains` for each key term
3. **Result Combination**: Unions results from multiple terms
4. **Fallback**: Uses original query if no key terms found

### 3. Views and API Endpoints

**Document Upload**: `POST /api/documents/upload/`
**Document Processing**: `GET /api/documents/process/{id}/`
**RAG Chat**: `POST /api/rag/chat/`
**Semantic Search**: `POST /api/rag/search/`

## Data Models

### Document Model
```python
class Document(models.Model):
    title = CharField
    description = TextField
    file = FileField
    document_type = CharField  # pdf, txt, docx
    file_size = IntegerField
    status = CharField  # uploaded, processing, processed, failed
    uploaded_at = DateTimeField
    user = ForeignKey(User)
```

### DocumentChunk Model
```python
class DocumentChunk(models.Model):
    document = ForeignKey(Document)
    chunk_index = IntegerField
    content = TextField
    embedding = JSONField  # 1536-dimensional vector
    embedding_model = CharField  # "text-embedding-ada-002"
    page_number = IntegerField
    created_at = DateTimeField
```

### SearchQuery Model
```python
class SearchQuery(models.Model):
    query_text = TextField
    query_embedding = JSONField
    vector_store = ForeignKey(VectorStore)
    results = JSONField
    total_results = IntegerField
    search_time = FloatField
    created_at = DateTimeField
```

### RAGSession Model
```python
class RAGSession(models.Model):
    title = CharField
    description = TextField
    vector_store = ForeignKey(VectorStore)
    message_count = IntegerField
    search_count = IntegerField
    total_tokens_used = IntegerField
    user = ForeignKey(User)
    created_at = DateTimeField
```

## API Endpoints

### Document Management
```
POST /api/documents/upload/          # Upload new document
GET  /api/documents/documents/       # List all documents
GET  /api/documents/process/{id}/    # Process specific document
```

### RAG Operations
```
POST /api/rag/chat/                 # RAG chat conversation
POST /api/rag/search/               # Semantic search
POST /api/rag/embed/                # Embed text
```

### Vector Store Management
```
GET  /api/rag/vector-stores/        # List vector stores
GET  /api/rag/embeddings/           # List embeddings
GET  /api/rag/search-queries/       # Search history
```

## Current Implementation Status

### ✅ Implemented Features
1. **Document Upload**: PDF, TXT file upload with validation
2. **Text Extraction**: PyPDF2 integration for PDF processing
3. **Chunking**: Word-based text chunking (~1000 chars)
4. **Embedding Generation**: OpenAI text-embedding-ada-002
5. **Text-based Search**: Key term extraction and search
6. **RAG Response**: Context building and LLM integration
7. **Session Management**: RAG conversation tracking
8. **Error Handling**: Fallback mechanisms and error logging

### 🔄 Current Search Method
- **Primary**: Text-based search with key term extraction
- **Fallback**: Direct query matching
- **Not Yet**: Semantic search using embeddings (embeddings are generated but not used for search)

### 📊 Performance Characteristics
- **Chunk Size**: ~1000 characters per chunk
- **Embedding Dimensions**: 1536 (OpenAI ada-002)
- **Search Results**: Top 3-5 chunks
- **Context Length**: 1000 characters per chunk in context

## Example Workflow

### Step 1: Document Upload
```bash
curl -X POST 'http://localhost:8000/api/documents/upload/' \
  -F 'file=@ankush_resume.pdf' \
  -F 'title=Ankush Resume' \
  -F 'description=Professional resume'
```

### Step 2: Document Processing
```bash
curl -X GET 'http://localhost:8000/api/documents/process/1/'
```

**What happens internally**:
1. Document status → "processing"
2. Extract text using PyPDF2
3. Create chunks (~1000 chars each)
4. Generate embeddings for each chunk
5. Store in database
6. Status → "processed"

### Step 3: RAG Chat
```bash
curl -X POST 'http://localhost:8000/api/rag/chat/' \
  -H 'Content-Type: application/json' \
  -d '{"message":"What company did Ankush work at?","use_rag":true}'
```

**What happens internally**:
1. Extract key terms: ["company", "ankush", "work"]
2. Search chunks: `content__icontains="ankush"`
3. Find relevant chunks with "Qoala" content
4. Build context: "Document 1: ankush_resume.pdf\nContent: Lead Software Engineer Qoala..."
5. Create prompt: "Based on this context, answer: What company did Ankush work at?"
6. Send to OpenAI GPT
7. Return: "Ankush Gupta worked at Qoala."

### Step 4: Search Results
```bash
curl -X POST 'http://localhost:8000/api/rag/search/' \
  -H 'Content-Type: application/json' \
  -d '{"query":"ankush skills"}'
```

**Returns**:
```json
{
  "query": "ankush skills",
  "results": [
    {
      "chunk_id": 12,
      "document_title": "ankush_resume.pdf",
      "content": "Software Engineering Leader with 13+ years...",
      "score": 0.8,
      "chunk_index": 0
    }
  ]
}
```

## Technical Details

### Embedding Process
1. **Model**: OpenAI text-embedding-ada-002
2. **Dimensions**: 1536
3. **Input**: Chunk text content
4. **Output**: List of 1536 float values
5. **Storage**: JSONField in DocumentChunk model

### Search Algorithm
1. **Query Processing**: Remove stop words, extract key terms
2. **Database Query**: `DocumentChunk.objects.filter(content__icontains=term)`
3. **Result Union**: Combine results from multiple terms
4. **Ranking**: Currently uses placeholder score (0.8)
5. **Limiting**: Top 3-5 results

### Context Building
1. **Chunk Selection**: Top search results
2. **Content Truncation**: 1000 characters per chunk
3. **Formatting**: "Document X: title\nContent: preview...\n"
4. **Combination**: Concatenate all chunks

### RAG Prompt Structure
```
You are a helpful AI assistant with access to the following document information about Ankush Gupta:

{context}

Based on the above document context, please answer the following question about Ankush Gupta. Be specific and extract the exact information from the documents. If the information is not available in the documents, say so clearly.

Question: {user_message}

Answer:
```

## Future Enhancements

### Potential Improvements
1. **Semantic Search**: Use embeddings for similarity-based search
2. **Vector Database**: Implement proper vector storage (ChromaDB, Pinecone)
3. **Hybrid Search**: Combine text and semantic search
4. **Caching**: Cache embeddings and search results
5. **Batch Processing**: Process multiple documents simultaneously
6. **Advanced Chunking**: Semantic chunking instead of fixed-size chunks

### Performance Optimizations
1. **Database Indexing**: Add indexes for search fields
2. **Async Processing**: Background document processing
3. **Connection Pooling**: Optimize database connections
4. **Response Caching**: Cache common queries
5. **Load Balancing**: Distribute processing across workers

This documentation provides a comprehensive understanding of the RAG process implementation in your codebase, including the current state and potential future improvements. 