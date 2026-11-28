import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_default_ai_provider():
    settings = Settings(_env_file=None)

    assert settings.AI_PROVIDER == "openai"


def test_provider_name_is_normalized():
    settings = Settings(
        _env_file=None,
        AI_PROVIDER="GEMINI",
    )

    assert settings.AI_PROVIDER == "gemini"


def test_anthropic_provider_is_accepted():
    settings = Settings(
        _env_file=None,
        AI_PROVIDER="anthropic",
    )

    assert settings.AI_PROVIDER == "anthropic"


def test_unknown_provider_is_rejected():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            AI_PROVIDER="unknown",
        )


def test_ai_request_timeout_must_be_positive():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            AI_REQUEST_TIMEOUT=0,
        )


def test_ai_request_timeout_has_maximum():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            AI_REQUEST_TIMEOUT=301,
        )
