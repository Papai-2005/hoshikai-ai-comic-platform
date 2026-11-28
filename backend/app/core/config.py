from pathlib import Path

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    APP_NAME: str = "HOSHIKAI API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = (
        "postgresql+psycopg://hoshikai_user:change_me"
        "@localhost:5432/hoshikai_db"
    )

    AI_PROVIDER: str = "openai"

    OPENAI_API_KEY: SecretStr | None = None
    OPENAI_MODEL: str = "gpt-4.1-mini"

    GEMINI_API_KEY: SecretStr | None = None
    GEMINI_MODEL: str = "gemini-2.5-flash"

    ANTHROPIC_API_KEY: SecretStr | None = None
    ANTHROPIC_MODEL: str = "claude-sonnet-4-5"

    AI_REQUEST_TIMEOUT: int = Field(default=60, gt=0, le=300)

    # Provider validation
    @field_validator("AI_PROVIDER")
    @classmethod
    def validate_ai_provider(cls, value: str) -> str:
        value = value.strip().lower()

        allowed_providers = {
            "openai",
            "gemini",
            "anthropic",
        }

        if value not in allowed_providers:
            raise ValueError(
                f"Unsupported AI provider: {value}. "
                f"Choose one of: {', '.join(sorted(allowed_providers))}."
            )

        return value

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()


