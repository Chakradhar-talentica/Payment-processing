"""
Application configuration settings.
Loads environment variables and provides centralized config.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "Payment Processing System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/payment_db"
    DATABASE_URL_SYNC: str = "postgresql://postgres:postgres@localhost:5432/payment_db"
    
    # JWT Authentication
    JWT_SECRET_KEY: str = "your-super-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Authorize.Net Sandbox Credentials
    AUTHORIZE_NET_API_LOGIN_ID: str = ""
    AUTHORIZE_NET_TRANSACTION_KEY: str = ""
    AUTHORIZE_NET_SANDBOX: bool = True  # Use sandbox environment
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()

