#!/usr/bin/env python3
"""
Setup script for the Generative AI & RAG Demo Project.

This script helps initialize the project by:
1. Creating necessary directories
2. Setting up environment files
3. Installing dependencies
4. Running initial migrations
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_step(step, description):
    """Print a formatted step message."""
    print(f"\n{'='*60}")
    print(f"STEP {step}: {description}")
    print(f"{'='*60}")

def run_command(command, cwd=None, check=True):
    """Run a shell command and handle errors."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            check=check,
            capture_output=True,
            text=True
        )
        if result.stdout:
            print(result.stdout)
        return result
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error: {e.stderr}")
        if check:
            sys.exit(1)
        return e

def create_directory(path):
    """Create directory if it doesn't exist."""
    Path(path).mkdir(parents=True, exist_ok=True)
    print(f"✓ Created directory: {path}")

def create_env_file():
    """Create .env file with default configuration."""
    env_content = """# Django Settings
SECRET_KEY=django-insecure-change-this-in-production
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
"""
    
    env_path = Path("backend/.env")
    if not env_path.exists():
        with open(env_path, "w") as f:
            f.write(env_content)
        print("✓ Created backend/.env file")
        print("⚠️  Please update OPENAI_API_KEY in backend/.env")
    else:
        print("✓ backend/.env file already exists")

def check_prerequisites():
    """Check if required software is installed."""
    print_step(1, "Checking Prerequisites")
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    print(f"✓ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Check if pip is available
    try:
        import pip
        print("✓ pip is available")
    except ImportError:
        print("❌ pip is not available")
        sys.exit(1)
    
    # Check if Node.js is available
    result = run_command("node --version", check=False)
    if result.returncode == 0:
        print(f"✓ Node.js is available: {result.stdout.strip()}")
    else:
        print("⚠️  Node.js not found. Please install Node.js 16+ for frontend development")
    
    # Check if npm is available
    result = run_command("npm --version", check=False)
    if result.returncode == 0:
        print(f"✓ npm is available: {result.stdout.strip()}")
    else:
        print("⚠️  npm not found. Please install npm for frontend development")

def setup_backend():
    """Set up the Django backend."""
    print_step(2, "Setting up Django Backend")
    
    # Create necessary directories
    create_directory("backend/logs")
    create_directory("backend/media")
    create_directory("backend/staticfiles")
    create_directory("backend/chroma_db")
    
    # Create .env file
    create_env_file()
    
    # Check if virtual environment exists
    venv_path = Path("backend/venv")
    if not venv_path.exists():
        print("Creating virtual environment...")
        run_command("python -m venv venv", cwd="backend")
        print("✓ Created virtual environment")
    else:
        print("✓ Virtual environment already exists")
    
    # Install Python dependencies
    print("Installing Python dependencies...")
    if os.name == 'nt':  # Windows
        pip_cmd = "venv\\Scripts\\pip install -r requirements.txt"
    else:  # Unix/Linux/macOS
        pip_cmd = "venv/bin/pip install -r requirements.txt"
    
    run_command(pip_cmd, cwd="backend")
    print("✓ Installed Python dependencies")
    
    # Run Django migrations
    print("Running Django migrations...")
    if os.name == 'nt':  # Windows
        python_cmd = "venv\\Scripts\\python manage.py"
    else:  # Unix/Linux/macOS
        python_cmd = "venv/bin/python manage.py"
    
    run_command(f"{python_cmd} makemigrations", cwd="backend")
    run_command(f"{python_cmd} migrate", cwd="backend")
    print("✓ Ran Django migrations")

def setup_frontend():
    """Set up the React frontend."""
    print_step(3, "Setting up React Frontend")
    
    # Check if node_modules exists
    node_modules_path = Path("frontend/node_modules")
    if not node_modules_path.exists():
        print("Installing Node.js dependencies...")
        run_command("npm install", cwd="frontend")
        print("✓ Installed Node.js dependencies")
    else:
        print("✓ Node.js dependencies already installed")

def create_sample_data():
    """Create sample data for testing."""
    print_step(4, "Creating Sample Data")
    
    # Create a sample document for testing
    sample_doc_path = Path("backend/sample_document.txt")
    if not sample_doc_path.exists():
        sample_content = """Sample Document for Testing

This is a sample document that can be used to test the RAG system.
It contains information about various topics that can be used for demonstration purposes.

Topics covered:
- Artificial Intelligence
- Machine Learning
- Natural Language Processing
- Deep Learning
- Neural Networks

This document will help you understand how the document processing and RAG system works.
"""
        with open(sample_doc_path, "w") as f:
            f.write(sample_content)
        print("✓ Created sample document: backend/sample_document.txt")

def print_next_steps():
    """Print next steps for the user."""
    print_step(5, "Next Steps")
    
    print("""
🎉 Setup completed successfully!

Next steps:

1. 🔑 Configure OpenAI API Key:
   - Edit backend/.env file
   - Replace 'your-openai-api-key-here' with your actual OpenAI API key

2. 🚀 Start the Backend:
   cd backend
   # On Windows:
   venv\\Scripts\\python manage.py runserver
   # On Unix/Linux/macOS:
   venv/bin/python manage.py runserver

3. 🎨 Start the Frontend:
   cd frontend
   npm start

4. 🌐 Access the Application:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Django Admin: http://localhost:8000/admin

5. 📚 Read the Documentation:
   - SETUP.md - Detailed setup instructions
   - docs/LEARNING_GUIDE.md - Comprehensive learning guide
   - README.md - Project overview

6. 🧪 Test the Features:
   - Chat with AI models
   - Upload and process documents
   - Test RAG functionality
   - Explore MCP tools

For help and troubleshooting, check the documentation or create an issue on GitHub.
""")

def main():
    """Main setup function."""
    print("🚀 Generative AI & RAG Demo Project Setup")
    print("This script will help you set up the project for development.")
    
    # Check prerequisites
    check_prerequisites()
    
    # Setup backend
    setup_backend()
    
    # Setup frontend
    setup_frontend()
    
    # Create sample data
    create_sample_data()
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main() 