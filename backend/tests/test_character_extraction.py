import asyncio

import pytest

from app.ai.providers.mock_character import MockCharacterProvider
from app.ai.schemas.character import CharacterExtractionRequest
from app.services.character_extraction import (
    CharacterExtractionServiceError,
    extract_page_characters,
)


def test_extract_page_characters_success():
    request = CharacterExtractionRequest(
        page_number=3,
        characters_detected=["Hero"],
    )

    result = asyncio.run(
        extract_page_characters(
            request,
            MockCharacterProvider(),
        )
    )

    assert result.page_number == 3
    assert len(result.observations) == 1
    assert result.observations[0].character_label == "Hero"


def test_service_rejects_wrong_page_number():
    class IncorrectPageProvider(MockCharacterProvider):
        async def extract_characters(self, request):
            result = await super().extract_characters(request)
            result.page_number = request.page_number + 1
            return result

    request = CharacterExtractionRequest(
        page_number=3,
        characters_detected=["Hero"],
    )

    with pytest.raises(CharacterExtractionServiceError):
        asyncio.run(
            extract_page_characters(
                request,
                IncorrectPageProvider(),
            )
        )


def test_service_rejects_observation_from_wrong_page():
    class IncorrectObservationProvider(MockCharacterProvider):
        async def extract_characters(self, request):
            result = await super().extract_characters(request)
            result.observations[0].page_number += 1
            return result

    request = CharacterExtractionRequest(
        page_number=3,
        characters_detected=["Hero"],
    )

    with pytest.raises(CharacterExtractionServiceError):
        asyncio.run(
            extract_page_characters(
                request,
                IncorrectObservationProvider(),
            )
        )
