# Connect-MCP Deployment Checklist

## Pre-Deployment Checklist

### ✅ Environment Setup
- [ ] Create `.env` file from `.env.example`
- [ ] Set strong `JWT_SECRET` (use: `openssl rand -hex 32`)
- [ ] Configure `SUPPORTED_CHAINS` for your needs
- [ ] Set appropriate `JWT_EXPIRATION_HOURS`
- [ ] Configure `ALLOWED_ORIGINS` for CORS
- [ ] Enable Redis if needed (`USE_REDIS=true`)
- [ ] Set production log level (`LOG_LEVEL=WARNING`)

### ✅ Security Configuration
- [ ] Change default JWT secret key
- [ ] Enable HTTPS in production (`REQUIRE_HTTPS=true`)
- [ ] Configure proper `ALLOWED_HOSTS`
- [ ] Set appropriate rate limits
- [ ] Enable token blacklist if needed
- [ ] Review and restrict CORS origins

### ✅ Infrastructure Requirements
- [ ] Python 3.9+ runtime
- [ ] Redis server (if `USE_REDIS=true`)
- [ ] Reverse proxy (nginx/Apache) for HTTPS
- [ ] Docker (optional, for containerized deployment)
- [ ] Load balancer (for high availability)

### ✅ Testing
- [ ] Run validation script: `./validate.sh`
- [ ] Execute test suite: `./scripts/test.sh`
- [ ] Verify Docker build: `docker build -t connect-mcp .`
- [ ] Test API endpoints manually
- [ ] Validate signature verification with real wallet

## Production Deployment Options

### Option 1: Docker Deployment (Recommended)

```bash
# 1. Prepare environment
cp .env.example .env
# Edit .env with production values

# 2. Build and deploy
docker-compose up -d

# 3. Verify deployment
curl http://localhost:8000/
curl http://localhost:8000/status
```

**✅ Verify:**
- [ ] Service responds to health checks
- [ ] Redis connection (if enabled)
- [ ] Logs are being written
- [ ] API documentation accessible

### Option 2: Local Production Deployment

```bash
# 1. Setup environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Configure production settings
cp .env.example .env
# Edit .env with production values

# 3. Start service
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

**✅ Verify:**
- [ ] Service starts without errors
- [ ] Multiple workers running
- [ ] Memory usage stable
- [ ] Response times acceptable

### Option 3: Cloud Deployment

#### AWS ECS/Fargate
```bash
# Build and push to ECR
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-west-2.amazonaws.com
docker build -t connect-mcp .
docker tag connect-mcp:latest <account>.dkr.ecr.us-west-2.amazonaws.com/connect-mcp:latest
docker push <account>.dkr.ecr.us-west-2.amazonaws.com/connect-mcp:latest
```

#### Google Cloud Run
```bash
gcloud builds submit --tag gcr.io/PROJECT-ID/connect-mcp
gcloud run deploy --image gcr.io/PROJECT-ID/connect-mcp --platform managed
```

## Post-Deployment Verification

### ✅ Health Checks
- [ ] `GET /` returns 200 with health status
- [ ] `GET /status` returns detailed service info
- [ ] `GET /metrics` returns usage statistics
- [ ] Service responds within 500ms

### ✅ Authentication Flow
- [ ] `POST /connect` accepts valid wallet address
- [ ] `POST /verify` validates signature correctly
- [ ] `GET /me` requires valid JWT token
- [ ] `POST /validate` works for other services

### ✅ Security Validation
- [ ] HTTPS redirects working (production)
- [ ] Rate limiting active
- [ ] CORS headers present
- [ ] Invalid requests rejected
- [ ] Error messages don't leak sensitive info

### ✅ Integration Testing
- [ ] Test with MetaMask wallet
- [ ] Verify multi-chain support
- [ ] Test token refresh flow
- [ ] Validate logout functionality
- [ ] Test session cleanup

### ✅ Performance Testing
- [ ] Load test with ab: `ab -n 1000 -c 10 http://localhost:8000/`
- [ ] Memory usage stable under load
- [ ] Response times acceptable
- [ ] No memory leaks over time

## Monitoring Setup

### ✅ Logging
- [ ] Logs being written to configured location
- [ ] Log rotation configured
- [ ] Error logs being captured
- [ ] Structured logging format

### ✅ Metrics (Optional)
- [ ] Prometheus metrics endpoint (if enabled)
- [ ] Grafana dashboard setup
- [ ] Alerting for error rates
- [ ] Performance monitoring

### ✅ Health Monitoring
- [ ] Uptime monitoring (Pingdom, etc.)
- [ ] HTTP status monitoring
- [ ] Response time alerts
- [ ] Dependency monitoring (Redis)

## Maintenance Tasks

### Daily
- [ ] Check error logs
- [ ] Verify service uptime
- [ ] Monitor response times
- [ ] Check Redis memory (if used)

### Weekly
- [ ] Review security logs
- [ ] Update dependencies (if needed)
- [ ] Performance analysis
- [ ] Backup configurations

### Monthly
- [ ] Security audit
- [ ] Load testing
- [ ] Documentation updates
- [ ] Dependency vulnerability scan

## Rollback Plan

### ✅ Rollback Preparation
- [ ] Previous version image/binary saved
- [ ] Database migration rollback scripts (N/A)
- [ ] Configuration backup
- [ ] Rollback procedure documented

### Emergency Rollback
```bash
# Docker rollback
docker-compose down
docker-compose up -d <previous-version>

# Local rollback
# Restore previous binary/configuration
systemctl restart connect-mcp
```

## Support Contacts

### ✅ Team Contacts
- [ ] Primary developer contact
- [ ] Infrastructure team contact
- [ ] Security team contact
- [ ] Emergency escalation path

## Deployment Sign-off

- [ ] **Security Review**: _________________________ Date: _______
- [ ] **Infrastructure Review**: ____________________ Date: _______
- [ ] **Development Sign-off**: _____________________ Date: _______
- [ ] **QA Validation**: ____________________________ Date: _______

## Go-Live Checklist

- [ ] All pre-deployment items complete
- [ ] Production deployment successful
- [ ] Post-deployment verification complete
- [ ] Monitoring and alerts active
- [ ] Team notified of go-live
- [ ] Documentation updated

---

**🎉 Deployment Complete!**

**Service URLs:**
- Health Check: `https://your-domain.com/`
- API Docs: `https://your-domain.com/docs`
- Status: `https://your-domain.com/status`

**Next Steps:**
1. Integrate with other Twin-MCP services
2. Update client applications with new endpoints
3. Monitor service performance and logs
4. Plan regular maintenance windows

---
*Checklist Version: 1.0*
*Last Updated: $(date)*
