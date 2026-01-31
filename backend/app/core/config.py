"""
Application Configuration

Centralized configuration using Pydantic Settings.
Loads from environment variables with sensible defaults.
"""

from typing import List
from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Project Info
    PROJECT_NAME: str = "Smart Invoice Generator"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False
    
    # Security
    SECRET_KEY: str = "change-this-in-production-use-openssl-rand-hex-32"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = "sqlite:///./data/invoice.db"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # File Upload
    UPLOAD_DIR: str = "./data/uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".jpg", ".jpeg", ".png"]
    
    # Invoice Defaults
    DEFAULT_VAT_RATE: float = 15.0  # Saudi Arabia VAT
    DEFAULT_CURRENCY: str = "SAR"
    DEFAULT_PAYMENT_TERMS_DAYS: int = 30
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()


# Ensure data directories exist
def ensure_directories():
    """Create necessary data directories if they don't exist."""
    directories = [
        "./data",
        "./data/uploads",
        "./data/invoices",
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


ensure_directories()
