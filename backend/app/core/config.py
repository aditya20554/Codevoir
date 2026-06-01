from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Verity"

    # LLM
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Auth (Google OAuth)
    OAUTH_CLIENT_ID: str = ""
    OAUTH_CLIENT_SECRET: str = ""
    APP_AUTH_SECRET: str = "change-this-local-dev-secret"
    FRONTEND_URL: str = "http://127.0.0.1:5176"

    # Interview config
    MAX_CONTEXT_MESSAGES: int = 20
    MAX_INTERVIEW_DURATION_MINUTES: int = 60
    MEMORY_SUMMARY_TRIGGER: int = 15
    CONTRADICTION_CONFIDENCE_THRESHOLD: float = 0.7


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
