import pytest

from app.ai.base import (
    AIProvider,
    AIProviderConfigurationError,
)
from app.ai.registry import AIProviderRegistry
from app.ai.schemas.generation import (
    TextGenerationRequest,
    TextGenerationResponse,
)


class FakeAIProvider(AIProvider):
    provider_name = "test-provider"

    async def generate_text(
        self,
        request: TextGenerationRequest,
    ) -> TextGenerationResponse:
        return TextGenerationResponse(
            content="Test response",
            provider=self.provider_name,
            model="test-model",
        )


def test_provider_interface_requires_implementation():
    with pytest.raises(TypeError):
        AIProvider()


def test_register_and_retrieve_provider():
    registry = AIProviderRegistry()
    provider = FakeAIProvider()

    registry.register(provider)

    assert registry.get("test-provider") is provider


def test_provider_names_are_case_insensitive():
    registry = AIProviderRegistry()
    provider = FakeAIProvider()

    registry.register(provider)

    assert registry.get("TEST-PROVIDER") is provider


def test_duplicate_provider_registration_is_rejected():
    registry = AIProviderRegistry()

    registry.register(FakeAIProvider())

    with pytest.raises(AIProviderConfigurationError):
        registry.register(FakeAIProvider())


def test_unknown_provider_is_rejected():
    registry = AIProviderRegistry()

    with pytest.raises(AIProviderConfigurationError):
        registry.get("unknown-provider")


def test_available_providers():
    registry = AIProviderRegistry()
    registry.register(FakeAIProvider())

    assert registry.available_providers() == ["test-provider"]
