"""Application settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    DATABASE_URL: str = "sqlite+aiosqlite:///./filestore.db"
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    STORAGE_PATH: str = "./storage"
    MAX_FILE_SIZE_MB: int = 10
    DEFAULT_QUOTA_MB: int = 100

    model_config = {"env_file": ".env"}


settings = Settings()
