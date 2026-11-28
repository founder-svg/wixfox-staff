from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "wixfox-workforce"
    APP_ENV: str = "production"
    DEBUG: bool = False
    SECRET_KEY: str = "wixfox-secret-key-replace-in-production-2026"
    API_PORT: int = 8000

    # PostgreSQL & pgvector
    POSTGRES_USER: str = "wixfox_admin"
    POSTGRES_PASSWORD: str = "wixfox_secret_2026"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "wixfox_workforce"
    DATABASE_URL: Optional[str] = None
    SYNC_DATABASE_URL: Optional[str] = None

    # Redis & Celery
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"

    # LLM Settings
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    DEEPSEEK_API_KEY: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    DEFAULT_LLM_MODEL: str = "gpt-4o"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIMENSION: int = 1536

    # n8n Integration
    N8N_BASE_URL: str = "http://localhost:5678"
    N8N_WEBHOOK_URL: str = "http://localhost:5678/"
    N8N_API_KEY: Optional[str] = None
    FASTAPI_PUBLIC_URL: str = "http://localhost:8000"

    # Mobile Approvals
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_ADMIN_CHAT_ID: Optional[str] = None
    WHATSAPP_TOKEN: Optional[str] = None
    WHATSAPP_PHONE_NUMBER_ID: Optional[str] = None
    WHATSAPP_VERIFY_TOKEN: str = "wixfox_webhook_verify_token_2026"
    WHATSAPP_ADMIN_PHONE: Optional[str] = None

    # GitHub
    GITHUB_ACCESS_TOKEN: Optional[str] = None
    GITHUB_ORG_OR_USER: str = "founder-svg"
    DEFAULT_REPO_NAME: str = "wixfox-staff"

    # Spend Caps (INR)
    DAILY_TOKEN_CAP_INR: float = 500.00
    SALES_DAILY_BUDGET_INR: float = 150.00
    DOCS_DAILY_BUDGET_INR: float = 100.00
    DEV_DAILY_BUDGET_INR: float = 200.00
    PM_DAILY_BUDGET_INR: float = 50.00
    FINANCE_DAILY_BUDGET_INR: float = 50.00

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def async_database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def sync_db_url(self) -> str:
        if self.SYNC_DATABASE_URL:
            return self.SYNC_DATABASE_URL
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

settings = Settings()
