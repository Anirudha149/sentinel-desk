from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "SentinelDesk API"
    DEBUG: bool = True
    
    # Database - using psycopg2 dialect for Windows compatibility
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/sentineldesk"
    
    # Security
    SECRET_KEY: str = "dev-secret-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
