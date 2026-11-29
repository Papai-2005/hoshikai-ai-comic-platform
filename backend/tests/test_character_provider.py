import asyncio

from app.ai.providers.mock_character import MockCharacterProvider
from app.ai.schemas.character import CharacterExtractionRequest


def test_mock_character_extraction():
    request = CharacterExtractionRequest(
        page_number=2,
        scene_description="A hero enters a city.",
        characters_detected=["Character A", "Character B"],
        actions_detected=["walking"],
        expressions_detected=["determined"],
    )

    provider = MockCharacterProvider()

    result = asyncio.run(
        provider.extract_characters(request)
    )

    assert result.page_number == 2
    assert len(result.observations) == 2

    first_character = result.observations[0]

    assert first_character.character_label == "Character A"
    assert first_character.page_number == 2
    assert first_character.actions == ["walking"]
    assert first_character.expressions == ["determined"]


def test_mock_provider_returns_empty_observations():
    request = CharacterExtractionRequest(
        page_number=1,
        characters_detected=[],
    )

    provider = MockCharacterProvider()

    result = asyncio.run(
        provider.extract_characters(request)
    )

    assert result.observations == []
