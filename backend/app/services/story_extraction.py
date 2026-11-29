from app.ai.schemas.story import (
    StoryEventExtractionRequest,
    StoryEventExtractionResponse,
)
from app.ai.story_base import (
    StoryEventExtractionError,
    StoryEventExtractionProvider,
)


class StoryExtractionServiceError(Exception):
    """Raised when story event extraction fails."""


async def extract_page_story_events(
    request: StoryEventExtractionRequest,
    provider: StoryEventExtractionProvider,
) -> StoryEventExtractionResponse:
    """Extract and validate story events from a comic page."""

    try:
        result = await provider.extract_events(request)

        if result.page_number != request.page_number:
            raise StoryExtractionServiceError(
                "Provider returned an incorrect page number."
            )

        for event in result.events:
            if event.page_number != request.page_number:
                raise StoryExtractionServiceError(
                    "Story event has an incorrect page number."
                )

        return result

    except StoryExtractionServiceError:
        raise

    except StoryEventExtractionError as error:
        raise StoryExtractionServiceError(
            "The story event extraction provider failed."
        ) from error

    except Exception as error:
        raise StoryExtractionServiceError(
            "Unexpected error during story event extraction."
        ) from error