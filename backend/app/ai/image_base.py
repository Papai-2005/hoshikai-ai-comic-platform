
from abc import ABC, abstractmethod

from app.ai.schemas.image_generation import (
    ImageGenerationRequest,
    ImageGenerationResult,
)


class ImageGenerationProvider(ABC):
    """Common interface for all image-generation providers."""

    provider_name: str

    @abstractmethod
    async def generate_image(
        self,
        request: ImageGenerationRequest,
    ) -> ImageGenerationResult:
        """Generate an image from a prompt."""
        raise NotImplementedError
