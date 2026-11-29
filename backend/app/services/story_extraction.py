
from app.ai.schemas.story import (
    StoryEventExtractionRequest,
    StoryEventExtractionResponse,
)
from app.ai.story_base import (
    StoryEventExtractionError,
    StoryEventExtractionProvider,
)


class StoryExtractionServiceError(Exception):
    pass


async def extract_page_story_events(
    request: StoryEventExtractionRequest,
    provider: StoryEventExtractionProvider,
) -> StoryEventExtractionResponse:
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

        for dialogue in result.dialogues:
            if dialogue.page_number != request.page_number:
                raise StoryExtractionServiceError(
                    "Dialogue has an incorrect page number."
                )

        for development in result.plot_developments:
            if development.page_number != request.page_number:
                raise StoryExtractionServiceError(
                    "Plot development has an incorrect page number."
                )

        for location in result.locations:
            if location.first_appearance_page > request.page_number:
                raise StoryExtractionServiceError(
                    "Location has an invalid first appearance page."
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
