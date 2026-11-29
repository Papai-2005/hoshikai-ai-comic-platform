from abc import ABC, abstractmethod

from app.ai.schemas.story import (
    StoryEventExtractionRequest,
    StoryEventExtractionResponse,
)


class StoryEventExtractionError(Exception):
    """Base exception for story event extraction failures."""


class StoryEventExtractionProvider(ABC):
    """Common interface for story event extraction providers."""

    provider_name: str

    @abstractmethod
    async def extract_events(
        self,
        request: StoryEventExtractionRequest,
    ) -> StoryEventExtractionResponse:
        """Extract important story events from a comic page."""
        raise NotImplementedError