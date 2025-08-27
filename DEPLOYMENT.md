# 🚀 Deployment Guide

This guide covers deploying your Generative AI RAG System to various platforms.

## 🏗️ Repository Structure Options

### Option 1: Single Repository (Recommended) ✅

```
gen-ai-rag-system/
├── backend/          # Django backend
├── frontend/         # React frontend
├── docs/            # Documentation
├── .github/         # GitHub Actions
├── docker-compose.yml
└── README.md
```

**Pros:**
- ✅ Easier to manage dependencies and versions
- ✅ Single CI/CD pipeline
- ✅ Better collaboration and code review
- ✅ Simpler deployment coordination
- ✅ Easier to maintain consistency

**Best for:** Small to medium teams, learning projects, startups

### Option 2: Separate Repositories

```
gen-ai-backend/      # Django backend only
gen-ai-frontend/     # React frontend only
gen-ai-docs/         # Documentation
```

**Pros:**
- ✅ Independent versioning
- ✅ Smaller repository sizes
- ✅ Team-specific access control

**Cons:**
- ❌ More complex CI/CD
- ❌ Coordination overhead
- ❌ Version synchronization challenges

**Best for:** Large teams, microservices architecture, enterprise

## 🐳 Docker Deployment

### Local Development

```bash
# Clone repository
git clone https://github.com/yourusername/gen-ai-rag-system.git
cd gen-ai-rag-system

# Copy environment files
cp backend/env.example backend/.env
cp frontend/env.example frontend/.env

# Edit environment variables
nano backend/.env
nano frontend/.env

# Start with Docker Compose
docker-compose up --build

# Access applications
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# Admin: http://localhost:8000/admin
```

### Production Docker

```bash
# Build production images
docker build -t gen-ai-backend:latest ./backend
docker build -t gen-ai-frontend:latest ./frontend

# Run with production environment
docker-compose -f docker-compose.prod.yml up -d
```

## 🌐 Platform-Specific Deployment

### 1. Railway (Recommended for Startups)

#### Backend Deployment

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login to Railway
railway login

# Initialize project
cd backend
railway init

# Deploy
railway up
```

#### Frontend Deployment

```bash
cd frontend
railway init
railway up
```

**Environment Variables:**
```bash
# Backend
OPENAI_API_KEY=your-key
SECRET_KEY=your-secret
DATABASE_URL=postgresql://...

# Frontend
REACT_APP_API_URL=https://your-backend.railway.app/api
```

### 2. Heroku

#### Backend Deployment

```bash
# Install Heroku CLI
curl https://cli-assets.heroku.com/install.sh | sh

# Login
heroku login

# Create app
cd backend
heroku create your-gen-ai-backend

# Add PostgreSQL
heroku addons:create heroku-postgresql:mini

# Set environment variables
heroku config:set OPENAI_API_KEY=your-key
heroku config:set SECRET_KEY=your-secret

# Deploy
git push heroku main
```

#### Frontend Deployment

```bash
cd frontend
heroku create your-gen-ai-frontend

# Build and deploy
npm run build
git add build
git commit -m "Add build files"
git push heroku main
```

### 3. Vercel (Frontend)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy frontend
cd frontend
vercel

# Set environment variables
vercel env add REACT_APP_API_URL
vercel env add REACT_APP_WS_URL
```

### 4. Netlify (Frontend)

```bash
# Build frontend
cd frontend
npm run build

# Deploy to Netlify
# Drag and drop build/ folder to Netlify dashboard

# Set environment variables in Netlify dashboard
REACT_APP_API_URL=https://your-backend.com/api
```

### 5. DigitalOcean App Platform

```yaml
# .do/app.yaml
name: gen-ai-system
services:
- name: backend
  source_dir: /backend
  github:
    repo: yourusername/gen-ai-rag-system
    branch: main
  run_command: python manage.py runserver 0.0.0.0:$PORT
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs

- name: frontend
  source_dir: /frontend
  github:
    repo: yourusername/gen-ai-rag-system
    branch: main
  run_command: npm start
  environment_slug: node-js
  instance_count: 1
  instance_size_slug: basic-xxs
```

## 🔐 Environment Configuration

### Backend (.env)

```bash
# Django
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgresql://user:pass@host:port/db

# OpenAI
OPENAI_API_KEY=your-openai-key

# ChromaDB
CHROMA_DB_PATH=/app/chroma_db

# Redis
REDIS_URL=redis://your-redis-host:6379/0

# CORS
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### Frontend (.env)

```bash
# Production
REACT_APP_API_URL=https://your-backend.com/api
REACT_APP_WS_URL=wss://your-backend.com/ws
GENERATE_SOURCEMAP=false
```

## 🚀 CI/CD Pipeline

### GitHub Actions

The project includes a comprehensive CI/CD pipeline:

```yaml
# .github/workflows/ci-cd.yml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]

jobs:
  - backend testing & linting
  - frontend testing & building
  - security scanning
  - deployment to staging/production
```

### Automated Deployment

1. **Develop Branch** → Staging Environment
2. **Main Branch** → Production Environment
3. **Pull Requests** → Automated Testing

## 📊 Monitoring & Analytics

### Backend Monitoring

```python
# backend/core/settings.py
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
    send_default_pii=True
)
```

### Frontend Monitoring

```javascript
// frontend/src/index.js
import * as Sentry from "@sentry/react";

Sentry.init({
  dsn: "your-sentry-dsn",
  environment: process.env.REACT_APP_ENVIRONMENT,
});
```

## 🔒 Security Considerations

### Production Security

1. **HTTPS Only**: Force HTTPS in production
2. **CORS**: Restrict allowed origins
3. **API Keys**: Secure environment variables
4. **Database**: Use connection pooling
5. **Rate Limiting**: Implement API rate limits

### Security Headers

```python
# backend/core/settings.py
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
X_FRAME_OPTIONS = 'DENY'
```

## 📈 Performance Optimization

### Backend Optimization

1. **Database Indexing**: Optimize query performance
2. **Caching**: Redis for frequently accessed data
3. **CDN**: Static file delivery
4. **Load Balancing**: Multiple backend instances

### Frontend Optimization

1. **Code Splitting**: Lazy load components
2. **Bundle Analysis**: Monitor bundle size
3. **Image Optimization**: Compress and optimize images
4. **Service Worker**: Offline functionality

## 🧪 Testing & Quality Assurance

### Backend Testing

```bash
# Run tests
cd backend
python manage.py test

# Run with coverage
coverage run --source='.' manage.py test
coverage report
coverage html
```

### Frontend Testing

```bash
# Run tests
cd frontend
npm test

# Run with coverage
npm test -- --coverage --watchAll=false

# E2E testing
npm run test:e2e
```

## 📝 Deployment Checklist

### Pre-Deployment

- [ ] Environment variables configured
- [ ] Database migrations ready
- [ ] Static files collected
- [ ] Security settings updated
- [ ] SSL certificates ready
- [ ] Domain DNS configured

### Post-Deployment

- [ ] Health checks passing
- [ ] Database connections working
- [ ] API endpoints responding
- [ ] Frontend loading correctly
- [ ] Monitoring alerts configured
- [ ] Backup strategy implemented

## 🆘 Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check DATABASE_URL format
   - Verify database permissions
   - Test connection manually

2. **Static Files Not Loading**
   - Run `python manage.py collectstatic`
   - Check STATIC_ROOT setting
   - Verify file permissions

3. **CORS Errors**
   - Update CORS_ALLOWED_ORIGINS
   - Check frontend API URL
   - Verify HTTPS/HTTP mismatch

4. **ChromaDB Issues**
   - Check CHROMA_DB_PATH
   - Verify directory permissions
   - Run `python manage.py populate_chromadb`

## 📚 Additional Resources

- [Django Deployment Checklist](https://docs.djangoproject.com/en/4.2/howto/deployment/checklist/)
- [React Production Build](https://create-react-app.dev/docs/production-build/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

---

**Need help?** Create an issue in the GitHub repository or check the troubleshooting section above.
