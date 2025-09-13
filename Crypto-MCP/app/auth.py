"""
Authentication middleware and utilities for Crypto-MCP
Integrates with Connect-MCP for token validation
"""
import jwt
import requests
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Any, Optional
import logging
from app.config import settings
from app.exceptions import AuthenticationError

logger = logging.getLogger(__name__)

security = HTTPBearer()

class ConnectMCPValidator:
    """Validates tokens with Connect-MCP service"""
    
    def __init__(self):
        self.connect_mcp_url = settings.connect_mcp_url
        self.validation_endpoint = settings.connect_mcp_validation_endpoint
        self.jwt_secret = settings.jwt_secret
        self.jwt_algorithm = settings.jwt_algorithm
    
    async def validate_token_remote(self, token: str) -> Dict[str, Any]:
        """Validate token via Connect-MCP API"""
        try:
            response = requests.post(
                f"{self.connect_mcp_url}{self.validation_endpoint}",
                json={"token": token},
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("valid"):
                    return {
                        "valid": True,
                        "address": result.get("address"),
                        "chain": result.get("chain", "ethereum"),
                        "expires_at": result.get("expires_at"),
                        "remaining_seconds": result.get("remaining_seconds")
                    }
                else:
                    return {"valid": False}
            else:
                logger.warning(f"Connect-MCP validation failed: {response.status_code}")
                return {"valid": False}
                
        except requests.RequestException as e:
            logger.error(f"Failed to validate token with Connect-MCP: {e}")
            # Fall back to local validation
            return await self.validate_token_local(token)
    
    async def validate_token_local(self, token: str) -> Dict[str, Any]:
        """Validate token locally using JWT secret"""
        try:
            payload = jwt.decode(
                token, 
                self.jwt_secret, 
                algorithms=[self.jwt_algorithm]
            )
            
            import time
            if payload.get("exp", 0) < time.time():
                return {"valid": False}
            
            return {
                "valid": True,
                "address": payload.get("sub"),
                "chain": payload.get("chain", "ethereum"),
                "expires_at": payload.get("exp"),
                "remaining_seconds": payload.get("exp", 0) - int(time.time())
            }
            
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return {"valid": False}
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {e}")
            return {"valid": False}
        except Exception as e:
            logger.error(f"Token validation error: {e}")
            return {"valid": False}
    
    async def validate_token(self, token: str) -> Dict[str, Any]:
        """Validate token - tries remote first, falls back to local"""
        # Try remote validation first
        result = await self.validate_token_remote(token)
        
        # If remote fails and we have JWT secret, try local
        if not result.get("valid") and self.jwt_secret:
            result = await self.validate_token_local(token)
        
        return result

# Global validator instance
validator = ConnectMCPValidator()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """Extract and validate user from JWT token"""
    token = credentials.credentials
    
    validation_result = await validator.validate_token(token)
    
    if not validation_result.get("valid"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return {
        "address": validation_result["address"],
        "chain": validation_result["chain"],
        "expires_at": validation_result["expires_at"],
        "remaining_seconds": validation_result["remaining_seconds"]
    }

async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False))
) -> Optional[Dict[str, Any]]:
    """Get user if token is provided, otherwise return None"""
    if not credentials:
        return None
    
    try:
        return await get_current_user(credentials)
    except HTTPException:
        return None

def require_chain(allowed_chains: list):
    """Decorator to require specific chains"""
    def chain_validator(user: Dict[str, Any] = Depends(get_current_user)):
        if user["chain"] not in allowed_chains:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Chain {user['chain']} not supported for this endpoint. Allowed: {allowed_chains}"
            )
        return user
    return chain_validator

# Pre-configured chain validators
require_ethereum = require_chain(["ethereum"])
require_polygon = require_chain(["polygon"])
require_bsc = require_chain(["bsc"])
require_evm_chains = require_chain(["ethereum", "polygon", "bsc"])
