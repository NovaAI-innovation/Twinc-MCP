from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
import time
import jwt
from typing import Optional, Set
import redis
import json

from app.config import settings
from app.logging_config import logger

# Token blacklist instance
token_blacklist = None

def init_token_blacklist():
    """Initialize token blacklist on application startup."""
    global token_blacklist
    token_blacklist = TokenBlacklist()
    return token_blacklist

# Rate limiter setup
limiter = Limiter(key_func=get_remote_address)

class TokenBlacklist:
    """Manage JWT token blacklist using Redis or in-memory storage."""
    
    def __init__(self):
        self._memory_blacklist: Set[str] = set()
        self._redis_client: Optional[redis.Redis] = None
        
        if settings.enable_token_blacklist and settings.use_redis:
            try:
                self._redis_client = redis.from_url(settings.redis_url, decode_responses=True)
                self._redis_client.ping()
                logger.info("Token blacklist using Redis storage")
            except Exception as e:
                logger.warning(f"Failed to connect to Redis for blacklist: {e}")
                logger.info("Token blacklist falling back to memory storage")
    
    def add_token(self, token: str, exp_time: int) -> None:
        """Add token to blacklist with expiration."""
        if self._redis_client:
            try:
                # Store until token would naturally expire
                ttl = max(1, exp_time - int(time.time()))
                self._redis_client.setex(f"blacklist:{token}", ttl, "1")
                logger.debug("Token added to Redis blacklist")
            except Exception as e:
                logger.error(f"Failed to add token to Redis blacklist: {e}")
                self._memory_blacklist.add(token)
        else:
            self._memory_blacklist.add(token)
            logger.debug("Token added to memory blacklist")
    
    def is_blacklisted(self, token: str) -> bool:
        """Check if token is blacklisted."""
        if self._redis_client:
            try:
                return bool(self._redis_client.exists(f"blacklist:{token}"))
            except Exception as e:
                logger.error(f"Failed to check token in Redis blacklist: {e}")
                return token in self._memory_blacklist
        else:
            return token in self._memory_blacklist
    
    def cleanup_expired(self) -> None:
        """Clean up expired tokens from memory storage."""
        # Redis handles expiration automatically
        if not self._redis_client:
            # For memory storage, we'd need to track expiration times
            # This is a simplified cleanup - in production, track exp times
            logger.debug("Memory blacklist cleanup - simplified implementation")

class SecurityMiddleware:
    """Security middleware for JWT validation and rate limiting."""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            request = Request(scope, receive)
            
            # Skip security checks for health endpoints
            if request.url.path in ["/", "/status", "/docs", "/redoc", "/openapi.json"]:
                await self.app(scope, receive, send)
                return
            
            # Rate limiting check
            try:
                await self._check_rate_limit(request)
            except RateLimitExceeded as e:
                response = JSONResponse(
                    status_code=429,
                    content={
                        "error": "RATE_LIMIT_EXCEEDED",
                        "message": "Too many requests",
                        "details": {"retry_after": str(e.retry_after)}
                    }
                )
                await response(scope, receive, send)
                return
            
            # Token blacklist check for authenticated endpoints
            if request.url.path not in ["/connect", "/verify"]:
                try:
                    await self._check_token_blacklist(request)
                except HTTPException as e:
                    response = JSONResponse(
                        status_code=e.status_code,
                        content={
                            "error": "TOKEN_ERROR",
                            "message": e.detail,
                            "details": {}
                        }
                    )
                    await response(scope, receive, send)
                    return
        
        await self.app(scope, receive, send)
    
    async def _check_rate_limit(self, request: Request):
        """Check rate limiting."""
        # This would integrate with slowapi limiter
        # Implementation depends on specific rate limiting strategy
        pass
    
    async def _check_token_blacklist(self, request: Request):
        """Check if token is blacklisted."""
        if not settings.enable_token_blacklist:
            return
            
        auth_header = request.headers.get("authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return
            
        token = auth_header.split(" ")[1]
        
        global token_blacklist
        if token_blacklist and token_blacklist.is_blacklisted(token):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been revoked"
            )

def add_security_middleware(app):
    """Add security middleware to FastAPI app."""
    app.add_middleware(SecurityMiddleware)
    
    # Add rate limiting middleware
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)
    
    logger.info("Security middleware initialized")

# Rate limit decorator for endpoints
def rate_limit(requests: str):
    """Rate limit decorator for endpoints."""
    return limiter.limit(requests)
