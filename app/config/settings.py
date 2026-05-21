"""
Application configuration and settings management.
Uses pydantic-settings for environment variable loading with .env support.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    # --- Application ---
    APP_NAME: str = "Org-Orchestrator"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = (
        "AI-powered compliance management orchestration platform for banks and regulated enterprises"
    )
    DEBUG: bool = True

    # --- Database ---
    DATABASE_URL: str = "sqlite+aiosqlite:///./org_orchestrator.db"
    DATABASE_ECHO: bool = False  # Set True to log all SQL queries

    # --- Redis (placeholder for future use) ---
    REDIS_URL: Optional[str] = None
    REDIS_ENABLED: bool = False

    # --- Escalation ---
    DEADLINE_CHECK_INTERVAL_SECONDS: int = 60  # How often to run deadline watcher
    ESCALATION_GRACE_PERIOD_HOURS: int = 0     # Hours after deadline before escalation

    # --- Webhooks ---
    WEBHOOK_ENABLED: bool = False
    WEBHOOK_URL: Optional[str] = None
    WEBHOOK_SECRET: Optional[str] = None

    # --- Notification Simulation ---
    NOTIFICATION_ENABLED: bool = True  # Simulated notifications (logged)

    # --- Pagination defaults ---
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # --- CORS ---
    CORS_ORIGINS: list[str] = ["*"]

    model_config = {"env_file": ".env", "case_sensitive": True}


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance (loaded once at startup)."""
    return Settings()
