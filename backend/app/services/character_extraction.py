from app.ai.character_base import (
    CharacterExtractionProvider,
    CharacterExtractionError,
)
from app.ai.schemas.character import (
    CharacterExtractionRequest,
    CharacterExtractionResponse,
)


class CharacterExtractionServiceError(Exception):
    """Raised when character extraction service fails."""


async def extract_page_characters(
    request: CharacterExtractionRequest,
    provider: CharacterExtractionProvider,
) -> CharacterExtractionResponse:
    """Extract structured character observations from a comic page."""

    try:
        result = await provider.extract_characters(request)

        if result.page_number != request.page_number:
            raise CharacterExtractionServiceError(
                "Provider returned an incorrect page number."
            )

        for observation in result.observations:
            if observation.page_number != request.page_number:
                raise CharacterExtractionServiceError(
                    "Character observation has an incorrect page number."
                )

        return result

    except CharacterExtractionServiceError:
        raise

    except CharacterExtractionError as error:
        raise CharacterExtractionServiceError(
            "The character extraction provider failed."
        ) from error

    except Exception as error:
        raise CharacterExtractionServiceError(
            "Unexpected error during character extraction."
        ) from error
