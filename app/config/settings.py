"""Application settings and configuration management."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application settings
    APP_NAME: str = "SpotShare API"
    DEBUG: bool = True

    # Database settings
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/spotshare"

    # Security settings
    SECRET_KEY: str = "your-secret-key-here-replace-with-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days

    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # OAuth Configuration
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/auth/google/callback"

    # Geocoding (optional - uses Nominatim if not set)
    GOOGLE_MAPS_API_KEY: str = ""

    # Frontend URL
    FRONTEND_URL: str = "http://localhost:3000"

    # Admin emails (comma-separated) for event CRUD - used for hackathon
    ADMIN_EMAILS: str = ""

    # Email Configuration
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "noreply@spotshare.app"
    EMAIL_ENABLED: bool = False  # Set to True to enable actual email sending

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Uses lru_cache to create a singleton pattern, ensuring settings
    are loaded only once during the application lifecycle.
    
    Returns:
        Settings: Application settings instance
    """
    return Settings()
