from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
import traceback
from app.logging_config import logger
from app.models import ErrorResponse

class ConnectMCPException(Exception):
    """Base exception for Connect-MCP"""
    def __init__(self, message: str, error_type: str = "INTERNAL_ERROR", details: dict = None):
        self.message = message
        self.error_type = error_type
        self.details = details or {}
        super().__init__(message)

class WalletConnectionError(ConnectMCPException):
    """Raised when wallet connection fails"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "WALLET_CONNECTION_ERROR", details)

class SignatureVerificationError(ConnectMCPException):
    """Raised when signature verification fails"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "SIGNATURE_VERIFICATION_ERROR", details)

class TokenError(ConnectMCPException):
    """Raised when JWT token operations fail"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "TOKEN_ERROR", details)

class NonceError(ConnectMCPException):
    """Raised when nonce operations fail"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, "NONCE_ERROR", details)

async def connect_mcp_exception_handler(request: Request, exc: ConnectMCPException) -> JSONResponse:
    """Handle Connect-MCP specific exceptions"""
    logger.error(f"Connect-MCP Exception: {exc.error_type} - {exc.message}", extra=exc.details)
    
    error_response = ErrorResponse(
        error=exc.error_type,
        message=exc.message,
        details=exc.details
    )
    
    # Map error types to HTTP status codes
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    if exc.error_type in ["WALLET_CONNECTION_ERROR", "SIGNATURE_VERIFICATION_ERROR", "NONCE_ERROR"]:
        status_code = status.HTTP_400_BAD_REQUEST
    elif exc.error_type == "TOKEN_ERROR":
        status_code = status.HTTP_401_UNAUTHORIZED
    
    return JSONResponse(
        status_code=status_code,
        content=error_response.dict()
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle validation errors"""
    logger.error(f"Validation error: {exc.errors()}")
    
    error_response = ErrorResponse(
        error="VALIDATION_ERROR",
        message="Request validation failed",
        details={"validation_errors": exc.errors()}
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.dict()
    )

async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle HTTP exceptions"""
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    
    error_response = ErrorResponse(
        error="HTTP_ERROR",
        message=exc.detail,
        details={"status_code": exc.status_code}
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict()
    )

async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all other exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}\n{traceback.format_exc()}")
    
    error_response = ErrorResponse(
        error="INTERNAL_ERROR",
        message="An unexpected error occurred",
        details={"exception_type": type(exc).__name__}
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.dict()
    )
