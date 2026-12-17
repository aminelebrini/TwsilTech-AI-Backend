from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "SmartLogi-TWSIL-TECH - Smart Delivery Management System (SDMS)"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # PostgreSQL Database
    DATABASE_URL: str

    # External LLM Chatbot REST API (httpx)
    LLM_API_URL: str
    LLM_API_KEY: str
    LLM_TIMEOUT_SECONDS: float = 15.0

    # File storage for Proof of Delivery (cheminpreuvelivraison)
    UPLOAD_DIR: str = "uploads/preuves"

    # Pagination defaults
    DEFAULT_PAGE_SIZE: int = 10
    MAX_PAGE_SIZE: int = 100

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()