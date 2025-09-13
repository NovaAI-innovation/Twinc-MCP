"""
Custom exceptions for Crypto-MCP
"""
from fastapi import HTTPException, status
from typing import Optional, Dict, Any
import time

class CryptoMCPException(Exception):
    """Base exception for Crypto-MCP"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

class AuthenticationError(CryptoMCPException):
    """Authentication related errors"""
    pass

class ValidationError(CryptoMCPException):
    """Data validation errors"""
    pass

class DatabaseError(CryptoMCPException):
    """Database operation errors"""
    pass

class ExternalAPIError(CryptoMCPException):
    """External API errors"""
    pass

class PortfolioError(CryptoMCPException):
    """Portfolio operation errors"""
    pass

class PositionError(CryptoMCPException):
    """Position management errors"""
    pass

class PnLCalculationError(CryptoMCPException):
    """PnL calculation errors"""
    pass

class RewardsError(CryptoMCPException):
    """Rewards operation errors"""
    pass

class ChainNotSupportedError(CryptoMCPException):
    """Unsupported blockchain error"""
    pass

class InsufficientDataError(CryptoMCPException):
    """Insufficient data for operation"""
    pass

# Exception to HTTP mapping
def crypto_mcp_exception_handler(request, exc: CryptoMCPException):
    """Convert CryptoMCPException to HTTP response"""
    error_map = {
        AuthenticationError: status.HTTP_401_UNAUTHORIZED,
        ValidationError: status.HTTP_400_BAD_REQUEST,
        DatabaseError: status.HTTP_500_INTERNAL_SERVER_ERROR,
        ExternalAPIError: status.HTTP_502_BAD_GATEWAY,
        PortfolioError: status.HTTP_400_BAD_REQUEST,
        PositionError: status.HTTP_400_BAD_REQUEST,
        PnLCalculationError: status.HTTP_422_UNPROCESSABLE_ENTITY,
        RewardsError: status.HTTP_400_BAD_REQUEST,
        ChainNotSupportedError: status.HTTP_400_BAD_REQUEST,
        InsufficientDataError: status.HTTP_409_CONFLICT,
    }
    
    status_code = error_map.get(type(exc), status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return {
        "error": exc.__class__.__name__.replace("Error", "").upper() + "_ERROR",
        "message": exc.message,
        "details": exc.details,
        "timestamp": int(time.time())
    }, status_code

def validation_exception_handler(request, exc):
    """Handle Pydantic validation errors"""
    return {
        "error": "VALIDATION_ERROR",
        "message": "Invalid input data",
        "details": {"validation_errors": exc.errors()},
        "timestamp": int(time.time())
    }, status.HTTP_422_UNPROCESSABLE_ENTITY

def http_exception_handler(request, exc: HTTPException):
    """Handle FastAPI HTTP exceptions"""
    return {
        "error": f"HTTP_{exc.status_code}",
        "message": exc.detail,
        "timestamp": int(time.time())
    }, exc.status_code

def general_exception_handler(request, exc: Exception):
    """Handle unexpected exceptions"""
    return {
        "error": "INTERNAL_SERVER_ERROR",
        "message": "An unexpected error occurred",
        "details": {"exception": str(exc)},
        "timestamp": int(time.time())
    }, status.HTTP_500_INTERNAL_SERVER_ERROR
