import logging
import logging.config
import os
import sys
from pathlib import Path
from app.config import settings

def setup_logging(log_level: str = "INFO", log_file: str = "crypto_mcp.log"):
    """Setup logging configuration for Crypto-MCP"""
    
    # Create logs directory if it doesn't exist
    log_dir = Path(log_file).parent
    log_dir.mkdir(exist_ok=True)
    
    # Logging configuration
    config = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'detailed': {
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
                'datefmt': '%Y-%m-%d %H:%M:%S',
            },
            'simple': {
                'format': '%(levelname)s - %(message)s',
            },
        },
        'handlers': {
            'console': {
                'class': 'logging.StreamHandler',
                'level': log_level,
                'formatter': 'simple',
                'stream': sys.stdout,
            },
            'file': {
                'class': 'logging.handlers.RotatingFileHandler',
                'level': log_level,
                'formatter': 'detailed',
                'filename': log_file,
                'maxBytes': 10 * 1024 * 1024,  # 10MB
                'backupCount': 5,
                'encoding': 'utf8',
            },
        },
        'loggers': {
            'app': {
                'level': log_level,
                'handlers': ['console', 'file'],
                'propagate': False,
            },
            'sqlalchemy.engine': {
                'level': 'WARNING',
                'handlers': ['console', 'file'],
                'propagate': False,
            },
            'uvicorn': {
                'level': 'INFO',
                'handlers': ['console', 'file'],
                'propagate': False,
            },
            'fastapi': {
                'level': 'INFO',
                'handlers': ['console', 'file'],
                'propagate': False,
            },
        },
        'root': {
            'level': log_level,
            'handlers': ['console', 'file'],
        },
    }
    
    logging.config.dictConfig(config)
    
    # Create logger for this module
    logger = logging.getLogger('app.logging_config')
    logger.info(f"Logging initialized - Level: {log_level}, File: {log_file}")
    
    return logging.getLogger('app')

# Initialize logging with settings
logger = setup_logging(settings.log_level, settings.log_file)
