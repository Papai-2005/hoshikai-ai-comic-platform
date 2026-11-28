from abc import ABC, abstractmethod

from app.ai.schemas.generation import (
    TextGenerationRequest,
    TextGenerationResponse,
)


class AIProviderError(Exception):
    """Base exception for AI provider failures."""


class AIProviderConfigurationError(AIProviderError):
    """Raised when an AI provider is incorrectly configured."""


class AIProviderRequestError(AIProviderError):
    """Raised when an AI provider request fails."""


class AIProvider(ABC):
    """Common interface that every AI provider must implement."""

    provider_name: str

    @abstractmethod
    async def generate_text(
        self,
        request: TextGenerationRequest,
    ) -> TextGenerationResponse:
        """Generate text using the configured AI provider."""
        raise NotImplementedError
