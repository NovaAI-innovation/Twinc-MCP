#!/bin/bash
set -e

echo "Running Connect-MCP test suite..."

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate || source venv/Scripts/activate
fi

# Set test environment variables
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
export TESTING=true
export LOG_LEVEL=WARNING
export USE_REDIS=false

# Create test logs directory
mkdir -p logs/tests

# Run different types of tests based on arguments
if [ "$1" = "unit" ]; then
    echo "Running unit tests only..."
    python -m pytest tests/test_storage.py tests/test_models.py -v --tb=short
    
elif [ "$1" = "integration" ]; then
    echo "Running integration tests only..."
    python -m pytest tests/test_main.py -v --tb=short
    
elif [ "$1" = "coverage" ]; then
    echo "Running tests with coverage report..."
    python -m pytest --cov=app --cov-report=html --cov-report=term-missing -v
    echo "Coverage report saved to htmlcov/index.html"
    
elif [ "$1" = "fast" ]; then
    echo "Running fast tests (excluding slow integration tests)..."
    python -m pytest -m "not slow" -v --tb=short
    
else
    echo "Running all tests..."
    python -m pytest tests/ -v --tb=short --durations=10
fi

# Check test results
if [ $? -eq 0 ]; then
    echo "✅ All tests passed!"
else
    echo "❌ Some tests failed"
    exit 1
fi
