"""
Configuration management for the geofence service
"""
import os
from dataclasses import dataclass


@dataclass
class Config:
    """Application configuration"""
    # Flask settings
    FLASK_ENV: str = os.getenv('FLASK_ENV', 'production')
    DEBUG: bool = FLASK_ENV == 'development'
    
    # Server settings
    HOST: str = os.getenv('HOST', '0.0.0.0')
    PORT: int = int(os.getenv('PORT', 5000))
    
    # Logging
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    
    # Event history
    MAX_EVENT_HISTORY: int = int(os.getenv('MAX_EVENT_HISTORY', 10000))
    
    # API limits
    MAX_EVENTS_QUERY_LIMIT: int = int(os.getenv('MAX_EVENTS_QUERY_LIMIT', 1000))


config = Config()
