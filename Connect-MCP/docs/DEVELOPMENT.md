# Connect-MCP Development Guide

## Project Structure

```
Connect-MCP/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application and endpoints
│   ├── config.py            # Configuration settings
│   ├── models.py            # Pydantic models
│   ├── storage.py           # Data storage (nonces, sessions)
│   ├── exceptions.py        # Custom exception classes
│   └── logging_config.py    # Logging configuration
├── middleware/
│   ├── __init__.py
│   └── security.py          # Security middleware and rate limiting
├── tests/
│   ├── __init__.py
│   ├── test_main.py         # API endpoint tests
│   ├── test_storage.py      # Storage layer tests
│   └── test_models.py       # Model validation tests
├── scripts/
│   ├── setup.sh             # Development environment setup
│   ├── run_dev.sh           # Start development server
│   ├── deploy.sh            # Production deployment
│   └── test.sh              # Test runner
├── docs/                    # Documentation
├── logs/                    # Application logs
├── docker-compose.yml       # Docker services configuration
├── Dockerfile              # Container image definition
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # Project documentation
```

## Development Workflow

### 1. Initial Setup

```bash
# Clone and setup
git clone <repository>
cd Connect-MCP
chmod +x scripts/*.sh
./scripts/setup.sh
```

### 2. Development Server

```bash
# Start development server with hot reload
./scripts/run_dev.sh

# Or manually
source venv/bin/activate
uvicorn app.main:app --reload
```

### 3. Testing

```bash
# Run all tests
./scripts/test.sh

# Run specific test types
./scripts/test.sh unit        # Unit tests only
./scripts/test.sh integration # Integration tests only
./scripts/test.sh coverage    # With coverage report
./scripts/test.sh fast        # Exclude slow tests

# Manual testing
python -m pytest tests/ -v
python -m pytest tests/test_main.py::TestAuthentication::test_verify_signature_success -v
```

### 4. Code Quality

```bash
# Format code
black app/ middleware/ tests/
isort app/ middleware/ tests/

# Type checking
mypy app/ middleware/

# Linting
flake8 app/ middleware/ tests/
```

## API Development

### Adding New Endpoints

1. **Define Models** (app/models.py)
```python
class NewRequest(BaseModel):
    field: str = Field(..., description="Field description")

class NewResponse(BaseModel):
    result: str = Field(..., description="Result description")
```

2. **Add Endpoint** (app/main.py)
```python
@app.post("/new-endpoint", response_model=NewResponse, tags=["Category"])
@rate_limit("10/minute")
async def new_endpoint(req: NewRequest, user: Dict[str, Any] = Depends(get_current_user)):
    """Endpoint description"""
    # Implementation here
    return NewResponse(result="success")
```

3. **Add Tests** (tests/test_main.py)
```python
def test_new_endpoint(self):
    token = self.get_auth_token()
    response = client.post("/new-endpoint", 
        json={"field": "value"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
```

### Authentication Flow

1. **Connect** - Generate nonce for wallet
2. **Sign** - User signs message with wallet
3. **Verify** - Verify signature and issue JWT
4. **Access** - Use JWT for authenticated endpoints

### Error Handling

Custom exceptions automatically return structured error responses:

```python
# Raises 400 with structured error
raise WalletConnectionError("Connection failed", details={"reason": "invalid_chain"})

# Returns:
{
    "error": "WALLET_CONNECTION_ERROR",
    "message": "Connection failed", 
    "details": {"reason": "invalid_chain"},
    "timestamp": 1634567890
}
```

## Configuration

Environment variables in `.env`:

```env
# Security
JWT_SECRET=your_super_secret_key
JWT_EXPIRATION_HOURS=24

# Database
USE_REDIS=false
REDIS_URL=redis://localhost:6379/0

# Rate Limiting  
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=3600

# Chains
SUPPORTED_CHAINS=["ethereum","polygon","bsc"]
DEFAULT_CHAIN=ethereum

# Development
DEBUG=false
LOG_LEVEL=INFO
```

## Storage Layer

### Nonce Storage
- **Memory**: Development (MemoryNonceStore)
- **Redis**: Production (RedisNonceStore)
- Auto-expiration after 5 minutes

### Session Storage
- Tracks active user sessions
- JWT session IDs for logout support
- Activity timestamps for monitoring

## Security Features

### Rate Limiting
```python
@rate_limit("10/minute")  # Per IP address
@rate_limit("100/hour")   # Alternative rates
```

### Token Blacklist
```python
# Enable in config
ENABLE_TOKEN_BLACKLIST=true

# Automatically blacklists on logout
# Checks on protected endpoints
```

### Multi-chain Support
- Ethereum, Polygon, BSC support
- Chain-specific nonce storage
- Chain validation in requests

## Deployment

### Docker (Recommended)
```bash
./scripts/deploy.sh docker
```

### Local Production
```bash
./scripts/deploy.sh local
```

### Manual Docker
```bash
docker-compose up -d
```

## Monitoring

### Health Endpoints
- `GET /` - Basic health check
- `GET /status` - Detailed status
- `GET /metrics` - Application metrics

### Logs
```bash
# Development
tail -f logs/connect_mcp.log

# Docker
docker-compose logs -f connect-mcp

# Structured logging with context
# [timestamp] - [level] - [function:line] - [message]
```

## Testing Strategy

### Unit Tests
- Model validation
- Storage operations  
- Utility functions

### Integration Tests
- Full authentication flow
- API endpoint behavior
- Error handling

### Load Testing
```bash
# Example with Apache Bench
ab -n 1000 -c 10 http://localhost:8000/

# Or use pytest-benchmark for Python
pytest tests/benchmark.py
```

## Troubleshooting

### Common Issues

1. **Import Errors**
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

2. **Redis Connection**
```bash
# Check Redis is running
redis-cli ping

# Or disable Redis
USE_REDIS=false
```

3. **Permission Errors**
```bash
chmod +x scripts/*.sh
```

4. **Port Already in Use**
```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Debug Mode

Enable detailed debugging:
```env
DEBUG=true
LOG_LEVEL=DEBUG
```

View debug logs:
```bash
tail -f logs/connect_mcp.log | grep DEBUG
```

## Twin-MCP Integration

Connect-MCP is the authentication gateway for the Twin-MCP ecosystem:

### For Other MCPs
```python
# Validate tokens from Connect-MCP
response = requests.post("http://connect-mcp:8000/validate", 
    json={"token": user_token}
)
if response.json()["valid"]:
    user_address = response.json()["address"]
    # Process authenticated request
```

### Shared Authentication
- JWT tokens work across all MCPs
- Consistent user addressing
- Centralized session management

## Contributing

1. Fork repository
2. Create feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Format code with black/isort
6. Submit pull request

### Code Standards
- Type hints required
- Docstrings for public functions
- Test coverage > 80%
- Follow FastAPI patterns
- Use structured logging
