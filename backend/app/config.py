from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_VERSION: str = "v1"
    PROJECT_NAME: str = "NEXA"
    
    # Security (with defaults for dev)
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ENCRYPTION_KEY: str = "dev-encryption-key-change-in-production"
    OAUTH_STATE_SECRET: str = "dev-oauth-secret-change-in-production"
    
    # Database
    DATABASE_URL: str = "postgresql://nexa_user:nexa_password@localhost:5432/nexa_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # Google OAuth
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GMAIL_REDIRECT_URI: str = "http://localhost:8001/api/v1/integrations/gmail/callback"
    
    # Meta OAuth
    META_APP_ID: str = ""
    META_APP_SECRET: str = ""
    META_WEBHOOK_VERIFY_TOKEN: str = ""
    META_WEBHOOK_SECRET: str = ""
    
    # OpenAI (Direct - optional)
    OPENAI_API_KEY: str = ""
    
    # Anthropic Claude (Direct - optional)
    ANTHROPIC_API_KEY: str = ""
    
    # Emergent (Universal Gateway - recommended)
    EMERGENT_LLM_KEY: str = ""
    
    # Default AI Configuration
    DEFAULT_AI_PROVIDER: str = "emergent"  # emergent | openai | claude
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_TEMPERATURE: float = 0.3
    
    # Frontend
    FRONTEND_URL: str = "http://localhost:3000"
    CORS_ORIGINS: str = "http://localhost:3000"
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
