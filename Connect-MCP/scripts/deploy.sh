#!/bin/bash
set -e

echo "Deploying Connect-MCP..."

# Build and start with Docker Compose
if [ "$1" = "docker" ]; then
    echo "Building and starting with Docker Compose..."
    
    # Check if docker-compose is available
    if command -v docker-compose >/dev/null 2>&1; then
        COMPOSE_CMD="docker-compose"
    elif command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
        COMPOSE_CMD="docker compose"
    else
        echo "Error: docker-compose or docker compose not found"
        exit 1
    fi
    
    # Build and start services
    $COMPOSE_CMD down
    $COMPOSE_CMD build
    $COMPOSE_CMD up -d
    
    echo "✓ Services started"
    echo "Connect-MCP: http://localhost:8000"
    echo "Redis: localhost:6379"
    
    # Wait for services to be ready
    echo "Waiting for services to be ready..."
    sleep 5
    
    # Health check
    if curl -f http://localhost:8000/ >/dev/null 2>&1; then
        echo "✓ Connect-MCP is healthy"
    else
        echo "⚠️  Connect-MCP health check failed"
        echo "Checking logs..."
        $COMPOSE_CMD logs connect-mcp --tail=20
    fi
    
elif [ "$1" = "local" ]; then
    echo "Deploying locally..."
    
    # Activate virtual environment
    source venv/bin/activate || source venv/Scripts/activate
    
    # Set production environment variables
    export DEBUG=false
    export LOG_LEVEL=INFO
    export RELOAD=false
    
    # Load environment variables
    if [ -f ".env" ]; then
        set -a
        source .env
        set +a
    fi
    
    # Start with gunicorn for production
    echo "Starting with Gunicorn..."
    gunicorn app.main:app \
        --bind 0.0.0.0:8000 \
        --workers 4 \
        --worker-class uvicorn.workers.UvicornWorker \
        --access-logfile logs/access.log \
        --error-logfile logs/error.log \
        --log-level info \
        --daemon
    
    echo "✓ Connect-MCP started with Gunicorn"
    echo "PID: $(pgrep -f "gunicorn.*app.main:app")"
    
else
    echo "Usage: $0 [docker|local]"
    echo ""
    echo "Options:"
    echo "  docker  - Deploy using Docker Compose (recommended)"
    echo "  local   - Deploy locally using Gunicorn"
    echo ""
    echo "Examples:"
    echo "  $0 docker"
    echo "  $0 local"
    exit 1
fi

echo ""
echo "🚀 Deployment complete!"
echo ""
echo "Useful commands:"
echo "  - View logs: docker-compose logs -f connect-mcp"
echo "  - Stop services: docker-compose down"
echo "  - View status: curl http://localhost:8000/status"
