
from app.ai.base import AIProviderConfigurationError
from app.ai.registry import AIProviderRegistry
from app.ai.providers.real_text import (
    OpenAITextProvider,
    GeminiTextProvider,
    AnthropicTextProvider,
)
from app.core.config import settings


def create_ai_provider_registry() -> AIProviderRegistry:
    registry = AIProviderRegistry()

    provider_name = settings.AI_PROVIDER

    if provider_name == "openai":
        if not settings.OPENAI_API_KEY:
            raise AIProviderConfigurationError(
                "OPENAI_API_KEY is not configured."
            )

        provider = OpenAITextProvider(
            api_key=settings.OPENAI_API_KEY.get_secret_value(),
            timeout=settings.AI_REQUEST_TIMEOUT,
        )

    elif provider_name == "gemini":
        if not settings.GEMINI_API_KEY:
            raise AIProviderConfigurationError(
                "GEMINI_API_KEY is not configured."
            )

        provider = GeminiTextProvider(
            api_key=settings.GEMINI_API_KEY.get_secret_value(),
            timeout=settings.AI_REQUEST_TIMEOUT,
        )

    elif provider_name == "anthropic":
        if not settings.ANTHROPIC_API_KEY:
            raise AIProviderConfigurationError(
                "ANTHROPIC_API_KEY is not configured."
            )

        provider = AnthropicTextProvider(
            api_key=settings.ANTHROPIC_API_KEY.get_secret_value(),
            timeout=settings.AI_REQUEST_TIMEOUT,
        )

    else:
        raise AIProviderConfigurationError(
            f"Unsupported AI provider: {provider_name}"
        )

    registry.register(provider)

    return registry
