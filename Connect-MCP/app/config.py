from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # JWT Configuration
    jwt_secret: str = "dev_secret_change_in_production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    
    # Redis Configuration
    redis_url: str = "redis://localhost:6379/0"
    use_redis: bool = False
    
    # API Configuration
    api_v1_prefix: str = "/api/v1"
    project_name: str = "Connect-MCP"
    version: str = "1.0.0"
    
    # CORS Configuration
    allowed_origins: List[str] = ["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:3000"]
    enable_cors: bool = True
    
    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_window: int = 3600  # 1 hour
    
    # Security
    require_https: bool = False
    allowed_hosts: List[str] = ["localhost", "127.0.0.1"]
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "connect_mcp.log"
    
    # Development Settings
    debug: bool = False
    reload: bool = True
    
    # Nonce Configuration
    nonce_expiration_minutes: int = 5
    max_nonce_attempts: int = 3
    
    # Token Blacklist
    enable_token_blacklist: bool = False
    token_blacklist_check_interval: int = 300
    
    # Monitoring
    enable_metrics: bool = True
    metrics_path: str = "/metrics"
    
    # Multi-chain Support
    supported_chains: List[str] = ["ethereum", "polygon", "bsc"]
    default_chain: str = "ethereum"
    
    # Wallet Configuration
    supported_wallet_types: List[str] = ["metamask", "walletconnect", "coinbase"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Create global settings instance
settings = Settings()
