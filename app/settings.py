from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Core
    SECRET_KEY: str = "change-me"
    ENV: Literal["dev", "prod", "test"] = "dev"

    # Session / Cookies
    SESSION_COOKIE_NAME: str = "finance_session"
    SESSION_COOKIE_SECURE: bool | None = None  # if None, derive from ENV
    SESSION_COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"

    # Session TTLs (seconds)
    SESSION_TTL: int = 60 * 60  # 1 hour
    REMEMBER_ME_TTL: int = 60 * 60 * 24 * 7  # 7 days

    # Rate limiting (login brute-force protection)
    LOGIN_RATE_LIMIT_ATTEMPTS: int = 5
    LOGIN_RATE_LIMIT_WINDOW: int = 60  # seconds
    LOGIN_BACKOFF_SECONDS: int = 60  # base backoff seconds

    # Seed user
    SEED_ADMIN_EMAIL: str = "admin@example.com"
    SEED_ADMIN_PASSWORD: str = "changeme123!"  # overridden by env in production

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def cookie_secure(self) -> bool:
        if self.SESSION_COOKIE_SECURE is not None:
            return self.SESSION_COOKIE_SECURE
        return self.ENV == "prod"


@lru_cache()
def get_settings() -> Settings:
    return Settings()  # reads from env
