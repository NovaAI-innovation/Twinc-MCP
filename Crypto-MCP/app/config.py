from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Application Configuration
    project_name: str = "Crypto-MCP"
    version: str = "1.0.0"
    api_v1_prefix: str = "/api/v1"
    debug: bool = False
    
    # Database Configuration
    database_url: str = "sqlite+aiosqlite:///./crypto_mcp.db"
    database_echo: bool = False
    
    # Connect-MCP Integration
    connect_mcp_url: str = "http://localhost:8000"
    connect_mcp_validation_endpoint: str = "/validate"
    jwt_secret: str = "dev_secret_change_in_production"  # Should match Connect-MCP
    jwt_algorithm: str = "HS256"
    
    # CORS Configuration
    allowed_origins: List[str] = ["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:3000"]
    enable_cors: bool = True
    
    # Rate Limiting
    rate_limit_requests: int = 1000
    rate_limit_window: int = 3600  # 1 hour
    
    # External APIs
    # Price data APIs (to be integrated with Oracle-MCP)
    coingecko_api_key: str = ""
    coinmarketcap_api_key: str = ""
    
    # DeFi Protocol APIs
    etherscan_api_key: str = ""
    polygonscan_api_key: str = ""
    bscscan_api_key: str = ""
    
    # Supported Chains
    supported_chains: List[str] = ["ethereum", "polygon", "bsc"]
    
    # Cache Configuration
    use_redis_cache: bool = False
    redis_url: str = "redis://localhost:6379/1"
    cache_ttl: int = 300  # 5 minutes
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/crypto_mcp.log"
    
    # Security
    require_https: bool = False
    allowed_hosts: List[str] = ["localhost", "127.0.0.1"]
    
    # Background Tasks
    enable_price_updates: bool = True
    price_update_interval: int = 60  # seconds
    
    # Portfolio Sync
    portfolio_sync_interval: int = 300  # 5 minutes
    max_concurrent_syncs: int = 10
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Create global settings instance
settings = Settings()
