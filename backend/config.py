from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    database_url: str
    database_echo: bool = False

    app_name: str = "Medication Reminder"
    app_env: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    allowed_origins: str = "http://localhost:3000,http://localhost:8000"

    rate_limit_requests: int = 100
    rate_limit_period_seconds: int = 60

    telegram_bot_token: str = ""
    telegram_webhook_secret: str = ""
    telegram_webhook_url: str = ""

    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_pool_recycle: int = 3600

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",")]


settings = Settings()
