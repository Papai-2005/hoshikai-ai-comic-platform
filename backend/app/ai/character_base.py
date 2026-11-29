from abc import ABC, abstractmethod

from app.ai.schemas.character import (
    CharacterExtractionRequest,
    CharacterExtractionResponse,
)


class CharacterExtractionError(Exception):
    """Base exception for character extraction failures."""


class CharacterExtractionProvider(ABC):
    """Common interface for character extraction providers."""

    provider_name: str

    @abstractmethod
    async def extract_characters(
        self,
        request: CharacterExtractionRequest,
    ) -> CharacterExtractionResponse:
        """Extract character observations from comic page analysis."""
        raise NotImplementedError
