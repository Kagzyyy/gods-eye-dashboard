from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    ANTHROPIC_API_KEY: str = ""
    NEWS_API_KEY: str = ""
    DATABASE_URL: str = "sqlite+aiosqlite:///./godseyedb.sqlite3"
    REFRESH_INTERVAL_MINUTES: int = 30
    MAX_NEWS_ARTICLES: int = 50
    MIN_SEVERITY_FOR_ANALYSIS: int = 2
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
