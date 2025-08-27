# Setup Instructions

## 🚀 Quick Start

This comprehensive demo project covers Generative AI, RAG, and MCP implementation. Follow these steps to get started.

## 📋 Prerequisites

- **Python 3.8+**
- **Node.js 16+**
- **OpenAI API Key**
- **Git**

## 🏗️ Project Structure

```
gen_ai/
├── backend/                 # Django Backend
│   ├── core/               # Main Django app
│   ├── chat/               # Chat functionality
│   ├── documents/          # Document management
│   ├── rag/               # RAG implementation
│   └── mcp/               # MCP implementation
├── frontend/               # React Frontend
└── docs/                  # Documentation
```

## 🔧 Backend Setup

### 1. Create Virtual Environment

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the `backend` directory:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_MAX_TOKENS=1000
OPENAI_TEMPERATURE=0.7

# Database (SQLite for development)
DATABASE_URL=sqlite:///db.sqlite3

# Redis (for Celery)
REDIS_URL=redis://localhost:6379/0

# ChromaDB
CHROMA_DB_PATH=./chroma_db
```

### 4. Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 6. Start Development Server

```bash
python manage.py runserver
```

The backend will be available at `http://localhost:8000`

## 🎨 Frontend Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Start Development Server

```bash
npm start
```

The frontend will be available at `http://localhost:3000`

## 🔄 Background Tasks (Optional)

For document processing and embedding generation:

### 1. Install Redis

**macOS:**
```bash
brew install redis
brew services start redis
```

**Ubuntu/Debian:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis-server
```

**Windows:**
Download from [Redis for Windows](https://github.com/microsoftarchive/redis/releases)

### 2. Start Celery Worker

```bash
cd backend
celery -A core worker --loglevel=info
```

## 🧪 Testing the Setup

### 1. Backend API Test

Visit `http://localhost:8000/api/chat/models/` to see available OpenAI models.

### 2. Frontend Test

Open `http://localhost:3000` and navigate through the different sections.

## 📚 Learning Path

### 1. **OpenAI Integration** (`/chat`)
- Basic chat functionality
- Model selection
- Streaming responses
- Conversation management

### 2. **Document Management** (`/documents`)
- File upload
- Text extraction
- Document chunking
- Processing status

### 3. **RAG System** (`/rag`)
- Vector embeddings
- Semantic search
- Context retrieval
- RAG-enhanced responses

### 4. **MCP Tools** (`/mcp`)
- Function calling
- Tool execution
- Model Context Protocol
- External integrations

## 🔍 Key Features Explained

### Generative AI with OpenAI

**What you'll learn:**
- OpenAI API integration
- Different models (GPT-4, GPT-3.5-turbo)
- Prompt engineering techniques
- Temperature and other parameters
- Streaming responses
- Function calling

**Implementation:**
- `backend/chat/services.py` - OpenAI service
- `backend/chat/views.py` - API endpoints
- `frontend/src/pages/ChatPage.tsx` - Chat interface

### RAG (Retrieval-Augmented Generation)

**What you'll learn:**
- Document ingestion and processing
- Vector embeddings (OpenAI, Sentence Transformers)
- Vector database (ChromaDB)
- Semantic search
- Context-aware responses
- Document chunking strategies

**Implementation:**
- `backend/rag/models.py` - Vector storage models
- `backend/rag/services.py` - RAG implementation
- `backend/documents/` - Document processing

### MCP (Model Context Protocol)

**What you'll learn:**
- Tool calling and function execution
- External API integration
- Function schemas
- Tool permissions and security
- Session management

**Implementation:**
- `backend/mcp/models.py` - Tool definitions
- `backend/mcp/services.py` - Tool execution
- `frontend/src/pages/MCPPage.tsx` - Tool interface

## 🛠️ Advanced Configuration

### Custom Embedding Models

Edit `backend/rag/models.py` to add custom embedding models:

```python
class EmbeddingModel(models.Model):
    name = models.CharField(max_length=255)
    model_type = models.CharField(max_length=30, choices=MODEL_TYPES)
    model_id = models.CharField(max_length=255)
    # ... other fields
```

### Custom Tools for MCP

Add new tools in `backend/mcp/models.py`:

```python
class Tool(models.Model):
    name = models.CharField(max_length=255, unique=True)
    function_name = models.CharField(max_length=255)
    parameters = models.JSONField(default=dict)
    # ... other fields
```

### Vector Database Configuration

Configure ChromaDB in `backend/core/settings.py`:

```python
CHROMA_DB_PATH = config('CHROMA_DB_PATH', default=os.path.join(BASE_DIR, 'chroma_db'))
```

## 🚨 Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure your API key is valid and has sufficient credits
   - Check the `.env` file configuration

2. **Database Migration Errors**
   - Delete `db.sqlite3` and run migrations again
   - Check for conflicting migrations

3. **Frontend Build Errors**
   - Clear `node_modules` and reinstall: `rm -rf node_modules && npm install`
   - Check Node.js version compatibility

4. **Celery Worker Issues**
   - Ensure Redis is running
   - Check Celery configuration in `backend/core/celery.py`

### Performance Optimization

1. **Database Indexing**
   - Add database indexes for frequently queried fields
   - Use database connection pooling

2. **Caching**
   - Implement Redis caching for embeddings
   - Cache frequently accessed documents

3. **Async Processing**
   - Use Celery for background tasks
   - Implement async API endpoints

## 📖 Next Steps

1. **Explore the Codebase**
   - Read through the models and services
   - Understand the API structure
   - Examine the frontend components

2. **Customize the Implementation**
   - Add your own tools to MCP
   - Implement custom embedding models
   - Extend the RAG system

3. **Production Deployment**
   - Set up proper database (PostgreSQL)
   - Configure production settings
   - Implement authentication
   - Set up monitoring and logging

4. **Advanced Features**
   - Multi-modal support (images, audio)
   - Advanced prompt engineering
   - Custom vector databases
   - Real-time collaboration

## 🎓 Educational Resources

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [LangChain Documentation](https://python.langchain.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Django Documentation](https://docs.djangoproject.com/)
- [React Documentation](https://react.dev/)

## 🤝 Contributing

This is a learning project. Feel free to:
- Add new features
- Improve documentation
- Fix bugs
- Share your implementations

## 📄 License

This project is for educational purposes. Use responsibly and in accordance with OpenAI's terms of service. 