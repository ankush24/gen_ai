#!/bin/bash

# 🚀 GitHub Repository Setup Script
# This script helps you set up your Generative AI RAG System repository

echo "🚀 Setting up GitHub Repository for Generative AI RAG System"
echo "=============================================================="

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

# Check if we're in a git repository
if [ ! -d ".git" ]; then
    echo "📁 Initializing Git repository..."
    git init
fi

# Get repository name from user
echo ""
echo "📝 Please enter your GitHub repository details:"
read -p "GitHub Username: " GITHUB_USERNAME
read -p "Repository Name (e.g., gen-ai-rag-system): " REPO_NAME
read -p "Repository Description: " REPO_DESCRIPTION

# Set default values if empty
REPO_NAME=${REPO_NAME:-gen-ai-rag-system}
REPO_DESCRIPTION=${REPO_DESCRIPTION:-"A comprehensive Generative AI RAG System with Django, React, and OpenAI"}

echo ""
echo "🔧 Setting up repository..."

# Add all files
git add .

# Initial commit
git commit -m "🚀 Initial commit: Generative AI RAG System

✨ Features:
- Django backend with OpenAI integration
- React frontend with modern UI
- RAG system with ChromaDB vector search
- MCP tools and function calling
- Comprehensive documentation
- Docker and CI/CD setup

🛠️ Tech Stack:
- Backend: Django, DRF, OpenAI, ChromaDB
- Frontend: React, Tailwind CSS
- Database: PostgreSQL, Redis
- Deployment: Docker, GitHub Actions"

# Add remote origin
git remote add origin "https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"

# Create main branch
git branch -M main

echo ""
echo "✅ Repository setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Create a new repository on GitHub: https://github.com/new"
echo "   - Name: $REPO_NAME"
echo "   - Description: $REPO_DESCRIPTION"
echo "   - Make it Public or Private (your choice)"
echo "   - Don't initialize with README (we already have one)"
echo ""
echo "2. Push to GitHub:"
echo "   git push -u origin main"
echo ""
echo "3. Set up GitHub Secrets (in repository settings):"
echo "   - OPENAI_API_KEY: Your OpenAI API key"
echo "   - SECRET_KEY: Django secret key"
echo "   - POSTGRES_PASSWORD: Database password"
echo ""
echo "4. Enable GitHub Actions (they should work automatically)"
echo ""
echo "5. Set up deployment platforms:"
echo "   - Backend: Railway, Heroku, or DigitalOcean"
echo "   - Frontend: Vercel, Netlify, or GitHub Pages"
echo ""
echo "🎉 Your repository is ready for deployment!"

# Create a quick setup reminder
cat > SETUP_REMINDER.md << EOF
# 🚀 Quick Setup Reminder

## Repository Created: $REPO_NAME

### GitHub Repository
- URL: https://github.com/$GITHUB_USERNAME/$REPO_NAME
- Description: $REPO_DESCRIPTION

### Next Steps
1. ✅ Repository initialized locally
2. 🔄 Create repository on GitHub
3. 🚀 Push code: \`git push -u origin main\`
4. 🔐 Set up GitHub Secrets
5. 🌐 Deploy to your chosen platform

### Useful Commands
\`\`\`bash
# Check status
git status

# Add changes
git add .

# Commit changes
git commit -m "Your commit message"

# Push to GitHub
git push origin main

# Pull latest changes
git pull origin main
\`\`\`

### Documentation
- [Deployment Guide](DEPLOYMENT.md)
- [ChromaDB Integration](docs/CHROMADB_INTEGRATION.md)
- [RAG Process](docs/RAG_PROCESS_DOCUMENTATION.md)

Happy coding! 🎉
EOF

echo ""
echo "📝 Created SETUP_REMINDER.md with next steps"
echo ""
echo "🎯 Ready to deploy your Generative AI RAG System!"
