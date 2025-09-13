#!/bin/bash
set -e

echo "Starting Connect-MCP development server..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    ./scripts/setup.sh
fi

# Activate virtual environment
source venv/bin/activate || source venv/Scripts/activate

# Set development environment variables
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
export DEBUG=true
export LOG_LEVEL=DEBUG

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env from example..."
    cp .env.example .env
fi

# Load environment variables
set -a
source .env
set +a

# Create logs directory
mkdir -p logs

echo "Starting server on http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo "Alternative docs: http://localhost:8000/redoc"
echo ""
echo "Press Ctrl+C to stop the server"

# Start the development server with hot reload
uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload \
    --reload-dir app \
    --reload-dir middleware \
    --log-level debug
