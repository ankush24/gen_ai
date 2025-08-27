# Python 3.13 Setup Guide

## 🚨 Python 3.13 Compatibility Issues

Python 3.13 is very new and many packages haven't been updated for compatibility yet. This guide provides alternative setup methods for Python 3.13 users.

## 🔧 Option 1: Use Alternative Setup Script

Run the alternative setup script that handles Python 3.13 compatibility:

```bash
python setup_alternative.py
```

This script will:
- Install packages one by one to handle failures gracefully
- Skip problematic packages that don't work with Python 3.13
- Provide a working base installation

## 🔧 Option 2: Manual Setup (Recommended)

### Step 1: Create Virtual Environment

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 2: Upgrade Core Tools

```bash
pip install --upgrade pip setuptools wheel
```

### Step 3: Install Core Dependencies

Install the essential packages that work with Python 3.13:

```bash
pip install Django==5.0.2
pip install djangorestframework==3.15.0
pip install django-cors-headers==4.3.1
pip install django-environ==0.11.2
pip install openai==1.12.0
pip install requests==2.31.0
pip install python-decouple==3.8
pip install celery==5.3.4
pip install redis==5.0.1
pip install django-debug-toolbar==4.2.0
```

### Step 4: Install Optional Dependencies

Try installing these packages one by one. Some may fail on Python 3.13:

```bash
# These may work
pip install numpy==1.24.3
pip install pandas==2.0.3

# These may fail - that's okay
pip install langchain==0.1.0
pip install langchain-openai==0.0.5
pip install chromadb==0.4.22
pip install sentence-transformers==2.2.2
pip install PyPDF2==3.0.1
pip install python-docx==1.1.0
pip install python-magic==0.4.27
pip install psycopg2-binary==2.9.9
```

### Step 5: Create Environment File

Create `backend/.env`:

```env
# Django Settings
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
```

### Step 6: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 7: Test Basic Functionality

```bash
python manage.py runserver
```

Visit http://localhost:8000/api/chat/models/ to test the API.

## 🔧 Option 3: Use Python 3.11 or 3.12 (Recommended)

The best solution is to use Python 3.11 or 3.12 for better compatibility:

### Install Python 3.11/3.12

**On macOS:**
```bash
# Using Homebrew
brew install python@3.11
# or
brew install python@3.12

# Using pyenv
pyenv install 3.11.9
pyenv local 3.11.9
```

**On Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3.11-pip
```

**On Windows:**
Download from [python.org](https://www.python.org/downloads/)

### Create New Virtual Environment

```bash
# Remove old venv
rm -rf backend/venv

# Create new venv with Python 3.11/3.12
python3.11 -m venv backend/venv
# or
python3.12 -m venv backend/venv

# Activate
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 🚨 Known Issues with Python 3.13

### Packages That May Not Work:
- `sentence-transformers` - May have compilation issues
- `chromadb` - May have dependency conflicts
- `python-magic` - May have system library issues
- `psycopg2-binary` - May not have Python 3.13 wheels
- `langchain` - May have dependency issues

### Workarounds:

1. **For sentence-transformers**: Use alternative embedding models
2. **For chromadb**: Use alternative vector databases like FAISS or Qdrant
3. **For python-magic**: Use python-magic-bin or skip file type detection
4. **For psycopg2**: Use psycopg3 or stick with SQLite for development
5. **For langchain**: Use direct OpenAI API calls instead

## 🔧 Alternative Package Versions

If you want to try alternative versions that might work better:

```bash
# Alternative embedding library
pip install transformers
pip install torch

# Alternative vector database
pip install faiss-cpu
# or
pip install qdrant-client

# Alternative file processing
pip install python-magic-bin
pip install pypdf

# Alternative database adapter
pip install psycopg3
```

## 🧪 Testing Your Setup

### Basic Functionality Test

Create a test script `test_setup.py`:

```python
import sys
print(f"Python version: {sys.version}")

try:
    import django
    print(f"Django version: {django.get_version()}")
except ImportError:
    print("Django not installed")

try:
    import openai
    print("OpenAI package installed")
except ImportError:
    print("OpenAI package not installed")

try:
    import numpy
    print(f"NumPy version: {numpy.__version__}")
except ImportError:
    print("NumPy not installed")

try:
    import pandas
    print(f"Pandas version: {pandas.__version__}")
except ImportError:
    print("Pandas not installed")
```

Run it:
```bash
python test_setup.py
```

### Django Test

```bash
cd backend
python manage.py check
```

## 🎯 Minimal Working Setup

If you only want the core functionality working:

```bash
# Essential packages only
pip install Django==5.0.2
pip install djangorestframework==3.15.0
pip install django-cors-headers==4.3.1
pip install openai==1.12.0
pip install requests==2.31.0
pip install python-decouple==3.8
```

This will give you:
- ✅ Basic Django backend
- ✅ OpenAI chat functionality
- ✅ REST API
- ❌ RAG features (need vector database)
- ❌ Document processing (need additional packages)
- ❌ MCP tools (need additional packages)

## 🆘 Getting Help

If you're still having issues:

1. **Check Python version**: `python --version`
2. **Check pip version**: `pip --version`
3. **Check virtual environment**: `which python` (should point to venv)
4. **Try upgrading pip**: `pip install --upgrade pip`
5. **Clear pip cache**: `pip cache purge`

## 📚 Resources

- [Python 3.13 Release Notes](https://docs.python.org/3.13/whatsnew/3.13.html)
- [Django Python Version Support](https://docs.djangoproject.com/en/5.0/faq/install/#what-python-version-can-i-use-with-django)
- [OpenAI Python Library](https://github.com/openai/openai-python)

## 🎉 Success Indicators

Your setup is working if you can:

1. ✅ Run `python manage.py runserver` without errors
2. ✅ Access http://localhost:8000/api/chat/models/
3. ✅ See a JSON response with model information
4. ✅ Start the frontend with `npm start`
5. ✅ Access http://localhost:3000

Even if some optional packages fail to install, the core functionality should work! 