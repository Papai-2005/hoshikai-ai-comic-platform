
from app.ai.schemas.vision import (
    VisionAnalysisRequest,
    VisionAnalysisResponse,
)
from app.ai.vision_base import (
    VisionProvider,
    VisionProviderError,
)
from app.services.image_loader import (
    ImageLoadingError,
    load_comic_page_image,
)


class ComicVisionAnalysisError(Exception):
    """Raised when comic page vision analysis fails."""


async def analyze_comic_page(
    request: VisionAnalysisRequest,
    provider: VisionProvider,
) -> VisionAnalysisResponse:
    """Load, validate and analyze a comic page."""

    try:
        image = load_comic_page_image(
            image_path=request.image_path,
        )

        result = await provider.analyze_image(
            request=request,
            image=image,
        )

        return result

    except ImageLoadingError as error:
        raise ComicVisionAnalysisError(
            f"Unable to load comic page image: {error}"
        ) from error

    except VisionProviderError as error:
        raise ComicVisionAnalysisError(
            "The vision provider failed to analyze the comic page."
        ) from error

    except Exception as error:
        raise ComicVisionAnalysisError(
            "Unexpected error during comic page analysis."
        ) from error
