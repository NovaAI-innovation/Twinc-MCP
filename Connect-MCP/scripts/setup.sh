#!/bin/bash
set -e

echo "Setting up Connect-MCP development environment..."

# Check if Python 3.9+ is available
python_version=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1-2)
required_version="3.9"

if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 9) else 1)" 2>/dev/null; then
    echo "Error: Python 3.9 or higher is required"
    exit 1
fi

echo "✓ Python version check passed"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate || source venv/Scripts/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "Creating directory structure..."
mkdir -p logs
mkdir -p tests/integration
mkdir -p docs
mkdir -p scripts

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from example..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration"
fi

# Create basic gitignore if it doesn't exist
if [ ! -f ".gitignore" ]; then
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Environment variables
.env
.env.local
.env.production

# Logs
logs/
*.log

# Testing
.coverage
htmlcov/
.pytest_cache/

# Redis dump
dump.rdb

# OS
.DS_Store
Thumbs.db

# Backup files
*.bak
EOF
    echo "✓ Created .gitignore"
fi

# Check if Redis is available (optional)
if command -v redis-cli >/dev/null 2>&1; then
    if redis-cli ping >/dev/null 2>&1; then
        echo "✓ Redis is available and running"
    else
        echo "⚠️  Redis is installed but not running (optional for development)"
    fi
else
    echo "⚠️  Redis not found (optional for development - using in-memory storage)"
fi

# Run basic tests to verify setup
echo "Running basic tests..."
if python -m pytest tests/ -v --tb=short; then
    echo "✓ All tests passed"
else
    echo "⚠️  Some tests failed - please check configuration"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Review and update .env with your configuration"
echo "2. Start the development server: ./scripts/run_dev.sh"
echo "3. Visit http://localhost:8000/docs for API documentation"
echo ""
echo "Useful commands:"
echo "  - Run tests: python -m pytest"
echo "  - Start server: uvicorn app.main:app --reload"
echo "  - Format code: black app/ && isort app/"
echo "  - Type check: mypy app/"
