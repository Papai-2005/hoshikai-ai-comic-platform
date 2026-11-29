
import asyncio
import json

import pytest

from app.ai.schemas.generation import TextGenerationResponse
from app.ai.schemas.story import StoryEventExtractionRequest
from app.ai.story_base import StoryEventExtractionError
from app.ai.story_extraction_provider import (
    AIStoryEventExtractionProvider,
)


class FakeAIProvider:
    provider_name = "fake"

    def __init__(self, content):
        self.content = content
        self.last_request = None

    async def generate_text(self, request):
        self.last_request = request

        return TextGenerationResponse(
            content=self.content,
            provider="fake",
            model="fake-model",
        )


def valid_response(page_number=3):
    return {
        "page_number": page_number,
        "events": [
            {
                "event_id": "event-001",
                "page_number": page_number,
                "event_type": "conflict",
                "description": "Two characters begin arguing.",
                "participants": ["Character A", "Character B"],
                "significance": "Introduces a conflict.",
                "evidence": ["An argument is visible."],
            }
        ],
        "dialogues": [
            {
                "dialogue_id": "dialogue-001",
                "page_number": page_number,
                "speaker": "Character A",
                "text": "We need to leave!",
                "dialogue_type": "spoken",
            }
        ],
        "locations": [
            {
                "location_id": "location-001",
                "name": "Old Mansion",
                "description": "An abandoned mansion.",
                "first_appearance_page": page_number,
            }
        ],
        "plot_developments": [
            {
                "plot_development_id": "plot-001",
                "page_number": page_number,
                "development_type": "conflict",
                "description": "A disagreement begins.",
                "involved_characters": ["Character A"],
                "related_event_ids": ["event-001"],
                "status": "ongoing",
            }
        ],
    }


def create_request():
    return StoryEventExtractionRequest(
        page_number=3,
        scene_description="Two characters are arguing.",
        extracted_text="We need to leave!",
        characters_detected=["Character A", "Character B"],
        actions_detected=["arguing"],
        location_candidates=["Old Mansion"],
    )


def test_ai_extraction_returns_structured_data():
    provider = FakeAIProvider(
        json.dumps(valid_response())
    )

    story_provider = AIStoryEventExtractionProvider(provider)

    result = asyncio.run(
        story_provider.extract_events(create_request())
    )

    assert result.page_number == 3
    assert len(result.events) == 1
    assert len(result.dialogues) == 1
    assert len(result.locations) == 1
    assert len(result.plot_developments) == 1


def test_ai_extraction_preserves_dialogue():
    provider = FakeAIProvider(
        json.dumps(valid_response())
    )

    story_provider = AIStoryEventExtractionProvider(provider)

    result = asyncio.run(
        story_provider.extract_events(create_request())
    )

    assert result.dialogues[0].text == "We need to leave!"
    assert result.dialogues[0].speaker == "Character A"


def test_ai_extraction_rejects_invalid_json():
    provider = FakeAIProvider("This is not JSON.")

    story_provider = AIStoryEventExtractionProvider(provider)

    with pytest.raises(StoryEventExtractionError):
        asyncio.run(
            story_provider.extract_events(create_request())
        )


def test_ai_extraction_rejects_wrong_page_number():
    provider = FakeAIProvider(
        json.dumps(valid_response(page_number=5))
    )

    story_provider = AIStoryEventExtractionProvider(provider)

    with pytest.raises(StoryEventExtractionError):
        asyncio.run(
            story_provider.extract_events(create_request())
        )


def test_ai_extraction_rejects_event_page_mismatch():
    data = valid_response()
    data["events"][0]["page_number"] = 4

    provider = FakeAIProvider(json.dumps(data))

    story_provider = AIStoryEventExtractionProvider(provider)

    with pytest.raises(StoryEventExtractionError):
        asyncio.run(
            story_provider.extract_events(create_request())
        )


def test_ai_extraction_rejects_future_location():
    data = valid_response()
    data["locations"][0]["first_appearance_page"] = 10

    provider = FakeAIProvider(json.dumps(data))

    story_provider = AIStoryEventExtractionProvider(provider)

    with pytest.raises(StoryEventExtractionError):
        asyncio.run(
            story_provider.extract_events(create_request())
        )


def test_ai_extraction_rejects_wrong_dialogue_page():
    data = valid_response()
    data["dialogues"][0]["page_number"] = 4

    provider = FakeAIProvider(json.dumps(data))

    story_provider = AIStoryEventExtractionProvider(provider)

    with pytest.raises(StoryEventExtractionError):
        asyncio.run(
            story_provider.extract_events(create_request())
        )


def test_ai_extraction_rejects_wrong_plot_page():
    data = valid_response()
    data["plot_developments"][0]["page_number"] = 4

    provider = FakeAIProvider(json.dumps(data))

    story_provider = AIStoryEventExtractionProvider(provider)

    with pytest.raises(StoryEventExtractionError):
        asyncio.run(
            story_provider.extract_events(create_request())
        )


def test_ai_extraction_sends_page_information_to_provider():
    provider = FakeAIProvider(
        json.dumps(valid_response())
    )

    story_provider = AIStoryEventExtractionProvider(provider)

    asyncio.run(
        story_provider.extract_events(create_request())
    )

    assert provider.last_request is not None
    assert len(provider.last_request.messages) == 2
    assert "Old Mansion" in provider.last_request.messages[1].content
    assert "We need to leave!" in provider.last_request.messages[1].content


def test_ai_extraction_handles_provider_failure():
    class FailingProvider:
        provider_name = "failing"

        async def generate_text(self, request):
            raise RuntimeError("Provider unavailable.")

    story_provider = AIStoryEventExtractionProvider(
        FailingProvider()
    )

    with pytest.raises(StoryEventExtractionError):
        asyncio.run(
            story_provider.extract_events(create_request())
        )
