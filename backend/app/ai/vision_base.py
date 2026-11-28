from abc import ABC, abstractmethod

from app.ai.schemas.vision import (
    VisionAnalysisRequest,
    VisionAnalysisResponse,
)
from app.services.image_loader import LoadedImage


class VisionProviderError(Exception):
    """Base exception for vision provider failures."""


class VisionProvider(ABC):
    """Common interface for all comic vision providers."""

    provider_name: str

    @abstractmethod
    async def analyze_image(
        self,
        request: VisionAnalysisRequest,
        image: LoadedImage,
    ) -> VisionAnalysisResponse:
        """Analyze a validated comic page image."""
        raise NotImplementedError

