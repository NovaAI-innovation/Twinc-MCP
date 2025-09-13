from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
import re

class ConnectRequest(BaseModel):
    address: str = Field(..., description="Ethereum wallet address")
    chain: Optional[str] = Field("ethereum", description="Blockchain network")
    wallet_type: Optional[str] = Field("metamask", description="Wallet provider type")
    
    @validator('address')
    def validate_address(cls, v):
        if not re.match(r'^0x[a-fA-F0-9]{40}$', v):
            raise ValueError('Invalid Ethereum address format')
        return v.lower()
    
    @validator('chain')
    def validate_chain(cls, v):
        if v and v not in ["ethereum", "polygon", "bsc"]:
            raise ValueError('Unsupported blockchain network')
        return v

class ConnectResponse(BaseModel):
    address: str = Field(..., description="Ethereum wallet address")
    nonce: str = Field(..., description="Nonce to be signed by the wallet")
    message: str = Field(..., description="Human-readable message to sign")
    chain: str = Field(..., description="Blockchain network")
    expires_at: int = Field(..., description="Nonce expiration timestamp")

class VerifyRequest(BaseModel):
    address: str = Field(..., description="Ethereum wallet address")
    signature: str = Field(..., description="Signature of the nonce")
    chain: Optional[str] = Field("ethereum", description="Blockchain network")
    
    @validator('address')
    def validate_address(cls, v):
        if not re.match(r'^0x[a-fA-F0-9]{40}$', v):
            raise ValueError('Invalid Ethereum address format')
        return v.lower()
    
    @validator('signature')
    def validate_signature(cls, v):
        if not re.match(r'^0x[a-fA-F0-9]{130}$', v):
            raise ValueError('Invalid signature format')
        return v

class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    address: str = Field(..., description="Wallet address associated with the token")
    chain: str = Field(..., description="Blockchain network")
    issued_at: int = Field(..., description="Token issue timestamp")

class UserInfo(BaseModel):
    address: str = Field(..., description="Ethereum wallet address")
    chain: str = Field(..., description="Blockchain network")
    issued_at: int = Field(..., description="Token issue timestamp")
    expires_at: int = Field(..., description="Token expiration timestamp")
    session_id: Optional[str] = Field(None, description="Session identifier")

class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[dict] = Field(None, description="Additional error details")
    timestamp: int = Field(..., description="Error timestamp")

class HealthResponse(BaseModel):
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: int = Field(..., description="Current timestamp")
    uptime: float = Field(..., description="Service uptime in seconds")
    chain_support: List[str] = Field(..., description="Supported blockchain networks")

class MetricsResponse(BaseModel):
    total_connections: int = Field(..., description="Total wallet connections")
    active_sessions: int = Field(..., description="Active user sessions")
    failed_authentications: int = Field(..., description="Failed authentication attempts")
    supported_chains: List[str] = Field(..., description="Supported blockchain networks")
    uptime_seconds: float = Field(..., description="Service uptime in seconds")

class ChainConfigRequest(BaseModel):
    chain: str = Field(..., description="Blockchain network identifier")
    rpc_url: Optional[str] = Field(None, description="RPC endpoint URL")
    chain_id: Optional[int] = Field(None, description="Chain ID")
    enabled: bool = Field(True, description="Whether chain is enabled")

class ChainConfigResponse(BaseModel):
    chain: str = Field(..., description="Blockchain network identifier") 
    chain_id: int = Field(..., description="Chain ID")
    enabled: bool = Field(..., description="Whether chain is enabled")
    rpc_url: Optional[str] = Field(None, description="RPC endpoint URL")

class SessionValidationRequest(BaseModel):
    token: str = Field(..., description="JWT token to validate")

class SessionValidationResponse(BaseModel):
    valid: bool = Field(..., description="Whether token is valid")
    address: Optional[str] = Field(None, description="Wallet address if valid")
    chain: Optional[str] = Field(None, description="Blockchain network if valid")
    expires_at: Optional[int] = Field(None, description="Token expiration if valid")
    remaining_seconds: Optional[int] = Field(None, description="Seconds until expiration")
