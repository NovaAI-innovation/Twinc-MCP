from fastapi import FastAPI, HTTPException, Depends, Request, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from web3 import Web3
from eth_account.messages import encode_defunct
import jwt
import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any

# Import our modules
from app.config import settings
from app.models import (
    ConnectRequest, ConnectResponse, VerifyRequest, TokenResponse,
    UserInfo, HealthResponse, ErrorResponse, MetricsResponse,
    SessionValidationRequest, SessionValidationResponse
)
from app.storage import nonce_store, session_store
from app.logging_config import logger, setup_logging
from app.exceptions import (
    ConnectMCPException, WalletConnectionError, SignatureVerificationError,
    TokenError, NonceError, connect_mcp_exception_handler,
    validation_exception_handler, http_exception_handler, general_exception_handler
)
from middleware.security import (
    add_security_middleware, rate_limit, init_token_blacklist, 
    token_blacklist
)

# Initialize logging
logger = setup_logging(settings.log_level, settings.log_file)

# Create FastAPI app
app = FastAPI(
    title=settings.project_name,
    description="Enterprise-grade Web3 wallet authentication and session management for the Twin-MCP ecosystem",
    version=settings.version,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
if settings.enable_cors:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

# Add security middleware
add_security_middleware(app)

# Add exception handlers
app.add_exception_handler(ConnectMCPException, connect_mcp_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Security setup
security = HTTPBearer()

# Application startup time and metrics
START_TIME = time.time()
METRICS = {
    "total_connections": 0,
    "successful_authentications": 0,
    "failed_authentications": 0,
    "active_sessions": 0
}

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """Extract and validate JWT token to get current user context"""
    try:
        payload = jwt.decode(
            credentials.credentials, 
            settings.jwt_secret, 
            algorithms=[settings.jwt_algorithm]
        )
        
        if payload.get("exp", 0) < time.time():
            raise TokenError("Token has expired")
            
        address = payload.get("sub")
        chain = payload.get("chain", "ethereum")
        session_id = payload.get("session_id")
        
        if not address:
            raise TokenError("Invalid token: missing subject")
        
        if session_id:
            session_store.update_activity(session_id)
            
        return {
            "address": address,
            "chain": chain,
            "session_id": session_id,
            "issued_at": payload.get("iat"),
            "expires_at": payload.get("exp")
        }
        
    except jwt.ExpiredSignatureError:
        raise TokenError("Token has expired")
    except jwt.InvalidTokenError:
        raise TokenError("Invalid token")
    except Exception as e:
        logger.error(f"Token validation error: {e}")
        raise TokenError("Token validation failed")

def create_message_for_signing(nonce: str, address: str, chain: str = "ethereum") -> str:
    """Create a human-readable message for wallet signing"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    return f"""Connect-MCP Authentication

Please sign this message to prove you own this wallet address.

Network: {chain.upper()}
Address: {address}
Nonce: {nonce}
Timestamp: {timestamp}

This request will not trigger a blockchain transaction or cost any gas fees.
This signature expires in {settings.nonce_expiration_minutes} minutes.

Connect-MCP v{settings.version}"""

async def cleanup_task():
    """Background task to cleanup expired nonces"""
    while True:
        try:
            cleaned = nonce_store.cleanup_expired()
            if cleaned > 0:
                logger.info(f"Cleaned up {cleaned} expired nonces")
        except Exception as e:
            logger.error(f"Error in cleanup task: {e}")
        
        await asyncio.sleep(300)

@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info(f"Starting {settings.project_name} v{settings.version}")
    logger.info(f"Supported chains: {settings.supported_chains}")
    
    init_token_blacklist()
    asyncio.create_task(cleanup_task())
    
@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Shutting down Connect-MCP")

@app.get("/", response_model=HealthResponse, tags=["Health"])
@rate_limit("60/minute")
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version=settings.version,
        timestamp=int(time.time()),
        uptime=time.time() - START_TIME,
        chain_support=settings.supported_chains
    )

@app.post("/connect", response_model=ConnectResponse, tags=["Authentication"])
@rate_limit("10/minute")
async def connect_wallet(req: ConnectRequest):
    """Initiate wallet connection by generating a unique nonce"""
    try:
        address = Web3.to_checksum_address(req.address)
        chain = req.chain or "ethereum"
        
        if chain not in settings.supported_chains:
            raise WalletConnectionError(f"Unsupported chain: {chain}")
        
        # Generate nonce
        nonce_seed = f"{address}-{chain}-{time.time()}"
        nonce = Web3.keccak(text=nonce_seed)[:32].hex()
        
        message = create_message_for_signing(nonce, address, chain)
        nonce_store.store_nonce(address, nonce, chain)
        
        METRICS["total_connections"] += 1
        
        expires_at = int(time.time()) + (settings.nonce_expiration_minutes * 60)
        
        return ConnectResponse(
            address=address,
            nonce=nonce,
            message=message,
            chain=chain,
            expires_at=expires_at
        )
        
    except Exception as e:
        METRICS["failed_authentications"] += 1
        raise WalletConnectionError(f"Failed to initiate wallet connection: {str(e)}")

@app.post("/verify", response_model=TokenResponse, tags=["Authentication"])
@rate_limit("10/minute")
async def verify_signature(req: VerifyRequest):
    """Verify wallet signature and issue JWT token"""
    try:
        address = Web3.to_checksum_address(req.address)
        chain = req.chain or "ethereum"
        
        # Retrieve nonce
        nonce = nonce_store.get_nonce(address, chain)
        if not nonce:
            raise NonceError("No nonce found for address. Please call /connect first.")
        
        # Create message that should have been signed
        message = create_message_for_signing(nonce, address, chain)
        
        # Verify signature
        try:
            recovered_address = Web3().eth.account.recover_message(
                encode_defunct(text=message),
                signature=req.signature
            )
        except Exception as e:
            raise SignatureVerificationError(f"Failed to recover address: {str(e)}")
        
        if recovered_address.lower() != address.lower():
            raise SignatureVerificationError("Signature verification failed")
        
        # Create session
        session_id = session_store.create_session(address, chain)
        
        # Generate JWT token
        now = int(time.time())
        exp_time = now + (settings.jwt_expiration_hours * 3600)
        
        payload = {
            "sub": address,
            "chain": chain,
            "session_id": session_id,
            "iat": now,
            "exp": exp_time,
            "iss": settings.project_name,
            "aud": "twin-mcp-ecosystem"
        }
        
        token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
        
        # Remove nonce after successful verification
        nonce_store.remove_nonce(address, chain)
        
        METRICS["successful_authentications"] += 1
        logger.info(f"Successfully authenticated wallet: {address} on {chain}")
        
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.jwt_expiration_hours * 3600,
            address=address,
            chain=chain,
            issued_at=now
        )
        
    except ConnectMCPException:
        METRICS["failed_authentications"] += 1
        raise
    except Exception as e:
        METRICS["failed_authentications"] += 1
        raise SignatureVerificationError(f"Signature verification failed: {str(e)}")

@app.get("/me", response_model=UserInfo, tags=["User"])
async def get_current_user_info(user: Dict[str, Any] = Depends(get_current_user)):
    """Get current authenticated user information"""
    return UserInfo(
        address=user["address"],
        chain=user["chain"],
        issued_at=user["issued_at"],
        expires_at=user["expires_at"],
        session_id=user.get("session_id")
    )

@app.post("/refresh", response_model=TokenResponse, tags=["Authentication"])
async def refresh_token(user: Dict[str, Any] = Depends(get_current_user)):
    """Refresh JWT token"""
    try:
        now = int(time.time())
        exp_time = now + (settings.jwt_expiration_hours * 3600)
        
        payload = {
            "sub": user["address"],
            "chain": user["chain"],
            "session_id": user.get("session_id"),
            "iat": now,
            "exp": exp_time,
            "iss": settings.project_name,
            "aud": "twin-mcp-ecosystem"
        }
        
        token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
        
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.jwt_expiration_hours * 3600,
            address=user["address"],
            chain=user["chain"],
            issued_at=now
        )
        
    except Exception as e:
        raise TokenError(f"Failed to refresh token: {str(e)}")

@app.post("/logout", tags=["Authentication"])
async def logout(user: Dict[str, Any] = Depends(get_current_user)):
    """Logout user and invalidate session"""
    try:
        session_id = user.get("session_id")
        if session_id:
            session_store.remove_session(session_id)
        
        # Add token to blacklist if enabled
        if settings.enable_token_blacklist and token_blacklist:
            # Note: This would require the actual token, not just user info
            pass
            
        logger.info(f"User logged out: {user['address']}")
        return {"message": "Successfully logged out", "address": user["address"]}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail="Logout failed")

@app.post("/validate", response_model=SessionValidationResponse, tags=["Validation"])
async def validate_session(req: SessionValidationRequest):
    """Validate JWT token for other MCPs"""
    try:
        payload = jwt.decode(
            req.token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm]
        )
        
        exp_time = payload.get("exp", 0)
        current_time = int(time.time())
        
        if exp_time < current_time:
            return SessionValidationResponse(
                valid=False,
                address=None,
                chain=None,
                expires_at=None,
                remaining_seconds=None
            )
        
        return SessionValidationResponse(
            valid=True,
            address=payload.get("sub"),
            chain=payload.get("chain", "ethereum"),
            expires_at=exp_time,
            remaining_seconds=exp_time - current_time
        )
        
    except:
        return SessionValidationResponse(
            valid=False,
            address=None,
            chain=None,
            expires_at=None,
            remaining_seconds=None
        )

@app.get("/metrics", response_model=MetricsResponse, tags=["Monitoring"])
async def get_metrics():
    """Get service metrics"""
    METRICS["active_sessions"] = session_store.get_active_sessions_count()
    
    return MetricsResponse(
        total_connections=METRICS["total_connections"],
        active_sessions=METRICS["active_sessions"],
        failed_authentications=METRICS["failed_authentications"],
        supported_chains=settings.supported_chains,
        uptime_seconds=time.time() - START_TIME
    )

@app.get("/status", tags=["Health"])
async def service_status():
    """Detailed service status"""
    return {
        "service": settings.project_name,
        "version": settings.version,
        "status": "operational",
        "timestamp": int(time.time()),
        "uptime_seconds": time.time() - START_TIME,
        "config": {
            "jwt_expiration_hours": settings.jwt_expiration_hours,
            "using_redis": settings.use_redis,
            "cors_enabled": settings.enable_cors,
            "supported_chains": settings.supported_chains,
            "rate_limiting": f"{settings.rate_limit_requests}/{settings.rate_limit_window}s"
        },
        "metrics": METRICS
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )
