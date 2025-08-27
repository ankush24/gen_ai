# 🚀 Generative AI RAG System

A comprehensive full-stack application demonstrating Generative AI, RAG (Retrieval-Augmented Generation), and MCP (Model Context Protocol) using Django, React, and OpenAI.

## 🏗️ Project Structure

```
gen_ai/
├── backend/                 # Django Backend
│   ├── core/               # Django project settings
│   ├── chat/               # Chat functionality
│   ├── documents/          # Document management
│   ├── rag/                # RAG system with ChromaDB
│   ├── mcp/                # Model Context Protocol
│   ├── manage.py           # Django management
│   └── requirements.txt    # Python dependencies
├── frontend/               # React Frontend
│   ├── src/                # Source code
│   ├── public/             # Public assets
│   └── package.json        # Node dependencies
├── docs/                   # Documentation
├── .github/                # GitHub Actions & templates
├── docker-compose.yml      # Docker setup
└── README.md               # This file
```

## ✨ Features

- **🤖 Generative AI**: OpenAI GPT-4/3.5 integration
- **🔍 RAG System**: Document retrieval with ChromaDB vector search
- **🛠️ MCP Tools**: Model Context Protocol implementation
- **📄 Document Processing**: PDF, TXT, DOCX support
- **🧠 Semantic Search**: Vector embeddings with similarity search
- **💬 Chat Interface**: Real-time AI conversations
- **📊 Analytics**: Search queries and RAG sessions tracking

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API Key
- Redis (for Celery)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/gen-ai-rag-system.git
cd gen-ai-rag-system
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your OpenAI API key

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start backend server
python manage.py runserver
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

### 4. Test ChromaDB Integration

```bash
cd backend
python test_chromadb.py
python manage.py populate_chromadb
```

## 🌐 API Endpoints

### Chat
- `POST /api/chat/completion/` - Chat completion
- `GET /api/chat/models/` - Available models

### RAG
- `POST /api/rag/chat/` - RAG-powered chat
- `POST /api/rag/search/` - Semantic search
- `GET /api/rag/chromadb-status/` - ChromaDB status

### Documents
- `POST /api/documents/upload/` - Upload document
- `GET /api/documents/process/{id}/` - Process document

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build individually
docker build -t gen-ai-backend ./backend
docker build -t gen-ai-frontend ./frontend
```

## 📚 Documentation

- [RAG Process Documentation](docs/RAG_PROCESS_DOCUMENTATION.md)
- [ChromaDB Integration](docs/CHROMADB_INTEGRATION.md)
- [RAG Flow Diagrams](docs/RAG_FLOW_DIAGRAMS.md)
- [Setup Guide](SETUP.md)

## 🔧 Development

### Backend Development

```bash
cd backend
python manage.py runserver
python manage.py shell
python manage.py test
```

### Frontend Development

```bash
cd frontend
npm start          # Development
npm run build     # Production build
npm test          # Run tests
```

### Database Management

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py shell
```

## 🚀 Deployment Options

### 1. Single Repository (Recommended)
- **Pros**: Easier management, single CI/CD, version consistency
- **Cons**: Larger repository size
- **Best for**: Small to medium teams, learning projects

### 2. Separate Repositories
- **Pros**: Independent versioning, smaller repos
- **Cons**: More complex CI/CD, coordination overhead
- **Best for**: Large teams, microservices architecture

### 3. Monorepo with Workspaces
- **Pros**: Shared dependencies, atomic commits
- **Cons**: Complex setup, learning curve
- **Best for**: Enterprise projects

## 🌍 Production Deployment

### Backend (Django)
- **Platforms**: Heroku, Railway, DigitalOcean, AWS
- **Database**: PostgreSQL, MySQL
- **Cache**: Redis
- **File Storage**: AWS S3, Cloudinary

### Frontend (React)
- **Platforms**: Vercel, Netlify, GitHub Pages
- **CDN**: Cloudflare, AWS CloudFront
- **Build**: Automated with GitHub Actions

## 📊 Monitoring & Analytics

- **Backend**: Django Debug Toolbar, Sentry
- **Frontend**: React DevTools, Lighthouse
- **Database**: Django Admin, Database monitoring
- **Performance**: Web Vitals, Core Web Metrics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT models
- ChromaDB for vector database
- Django and React communities
- Contributors and maintainers

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/gen-ai-rag-system/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/gen-ai-rag-system/discussions)
- **Wiki**: [Project Wiki](https://github.com/yourusername/gen-ai-rag-system/wiki)

---

**⭐ Star this repository if you find it helpful!** 