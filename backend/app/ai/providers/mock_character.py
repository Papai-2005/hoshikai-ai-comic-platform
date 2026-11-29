from app.ai.character_base import CharacterExtractionProvider
from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterExtractionRequest,
    CharacterExtractionResponse,
    CharacterObservation,
)


class MockCharacterProvider(CharacterExtractionProvider):
    """Simulated character extraction provider."""

    provider_name = "mock"

    async def extract_characters(
        self,
        request: CharacterExtractionRequest,
    ) -> CharacterExtractionResponse:

        observations = []

        for index, character_label in enumerate(
            request.characters_detected,
            start=1,
        ):
            observation = CharacterObservation(
                character_label=character_label,
                page_number=request.page_number,
                visual_description=(
                    f"Mock observation for {character_label}. "
                    "Actual visual analysis requires a real AI provider."
                ),
                appearance=CharacterAppearance(),
                clothing=CharacterClothing(),
                expressions=request.expressions_detected,
                actions=request.actions_detected,
                dialogue=[],
            )

            observations.append(observation)

        return CharacterExtractionResponse(
            page_number=request.page_number,
            observations=observations,
        )
