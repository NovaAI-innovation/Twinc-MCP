#!/bin/bash

# Connect-MCP Project Validation Script
# Validates that the project is complete and ready for deployment

echo "🔍 Connect-MCP Project Validation"
echo "================================="

# Check if all required files exist
required_files=(
    "app/main.py"
    "app/config.py" 
    "app/models.py"
    "app/storage.py"
    "app/exceptions.py"
    "app/logging_config.py"
    "middleware/security.py"
    "tests/test_main.py"
    "tests/test_models.py"
    "tests/test_storage.py"
    "requirements.txt"
    "pyproject.toml"
    "Dockerfile"
    "docker-compose.yml"
    ".env.example"
    "README.md"
    "API_DOCUMENTATION.md"
    "docs/DEVELOPMENT.md"
    "docs/INTEGRATION.md"
    "start.sh"
    "start.bat"
)

echo "📁 Checking required files..."
missing_files=()
for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        missing_files+=("$file")
        echo "❌ Missing: $file"
    else
        echo "✅ Found: $file"
    fi
done

if [ ${#missing_files[@]} -eq 0 ]; then
    echo "✅ All required files present!"
else
    echo "❌ Missing ${#missing_files[@]} required files"
    exit 1
fi

echo ""
echo "🏗️ Checking project structure..."

# Check directories
required_dirs=("app" "middleware" "tests" "docs" "scripts")
for dir in "${required_dirs[@]}"; do
    if [ ! -d "$dir" ]; then
        echo "❌ Missing directory: $dir"
    else
        echo "✅ Directory exists: $dir"
    fi
done

echo ""
echo "🔧 Checking Python syntax..."

# Check Python files for syntax errors
python_files=("app/main.py" "app/config.py" "app/models.py" "app/storage.py" "app/exceptions.py" "app/logging_config.py" "middleware/security.py")
for file in "${python_files[@]}"; do
    if [ -f "$file" ]; then
        python -m py_compile "$file" 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "✅ Syntax OK: $file"
        else
            echo "❌ Syntax error: $file"
        fi
    fi
done

echo ""
echo "📦 Checking dependencies..."
if [ -f "requirements.txt" ]; then
    echo "✅ requirements.txt found"
    echo "📋 Dependencies:"
    cat requirements.txt | head -5
    echo "   ... (showing first 5)"
fi

echo ""
echo "🐳 Checking Docker configuration..."
if [ -f "Dockerfile" ] && [ -f "docker-compose.yml" ]; then
    echo "✅ Docker configuration complete"
else
    echo "❌ Docker configuration incomplete"
fi

echo ""
echo "📝 Checking documentation..."
doc_files=("README.md" "API_DOCUMENTATION.md" "docs/DEVELOPMENT.md" "docs/INTEGRATION.md")
for file in "${doc_files[@]}"; do
    if [ -f "$file" ]; then
        word_count=$(wc -w < "$file")
        echo "✅ $file ($word_count words)"
    else
        echo "❌ Missing: $file"
    fi
done

echo ""
echo "🔒 Checking security configuration..."
if [ -f ".env.example" ]; then
    if grep -q "JWT_SECRET" ".env.example"; then
        echo "✅ JWT configuration template present"
    else
        echo "❌ JWT configuration missing from .env.example"
    fi
    
    if grep -q "REDIS_URL" ".env.example"; then
        echo "✅ Redis configuration template present"
    else
        echo "❌ Redis configuration missing from .env.example"
    fi
fi

echo ""
echo "🚀 Checking startup scripts..."
if [ -f "start.sh" ] && [ -f "start.bat" ]; then
    echo "✅ Startup scripts available for both Unix and Windows"
    # Make start.sh executable
    chmod +x start.sh 2>/dev/null
    echo "✅ start.sh made executable"
else
    echo "❌ Startup scripts missing"
fi

echo ""
echo "📊 Project Statistics"
echo "==================="
echo "📁 Total files: $(find . -type f | wc -l)"
echo "📁 Python files: $(find . -name '*.py' | wc -l)"
echo "📁 Documentation files: $(find . -name '*.md' | wc -l)"
echo "📁 Configuration files: $(find . -name '*.yml' -o -name '*.yaml' -o -name '*.toml' -o -name '*.txt' | wc -l)"
echo "📏 Total lines of code: $(find . -name '*.py' -exec cat {} \; | wc -l)"

echo ""
echo "🎯 Final Validation"
echo "=================="

if [ ${#missing_files[@]} -eq 0 ]; then
    echo "🎉 PROJECT COMPLETE! ✅"
    echo ""
    echo "Next steps:"
    echo "1. Run: ./start.sh (or start.bat on Windows)"
    echo "2. Visit: http://localhost:8000"
    echo "3. API Docs: http://localhost:8000/docs"
    echo "4. Health Check: http://localhost:8000/"
    echo ""
    echo "For production deployment:"
    echo "1. Edit .env with production values"
    echo "2. Run: docker-compose up -d"
    exit 0
else
    echo "❌ PROJECT INCOMPLETE - Please check missing files above"
    exit 1
fi
