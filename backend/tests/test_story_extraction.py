import asyncio

import pytest

from app.ai.providers.mock_story import MockStoryProvider
from app.ai.schemas.story import (
    StoryEvent,
    StoryEventExtractionRequest,
    StoryEventExtractionResponse,
)
from app.ai.story_base import StoryEventExtractionError
from app.services.story_extraction import (
    StoryExtractionServiceError,
    extract_page_story_events,
)


def test_successful_story_event_extraction():
    request = StoryEventExtractionRequest(
        page_number=5,
        scene_description="The hero protects a village.",
        characters_detected=["Hero"],
        actions_detected=["protecting"],
    )

    result = asyncio.run(
        extract_page_story_events(
            request,
            MockStoryProvider(),
        )
    )

    assert result.page_number == 5
    assert len(result.events) == 1
    assert result.events[0].participants == ["Hero"]


def test_empty_page_returns_no_events():
    request = StoryEventExtractionRequest(page_number=3)

    result = asyncio.run(
        extract_page_story_events(
            request,
            MockStoryProvider(),
        )
    )

    assert result.page_number == 3
    assert result.events == []


def test_rejects_incorrect_response_page_number():

    class IncorrectProvider:
        async def extract_events(self, request):
            return StoryEventExtractionResponse(
                page_number=99,
                events=[],
            )

    request = StoryEventExtractionRequest(page_number=5)

    with pytest.raises(StoryExtractionServiceError):
        asyncio.run(
            extract_page_story_events(
                request,
                IncorrectProvider(),
            )
        )


def test_rejects_event_from_incorrect_page():

    class IncorrectProvider:
        async def extract_events(self, request):
            return StoryEventExtractionResponse(
                page_number=request.page_number,
                events=[
                    StoryEvent(
                        event_id="test-event",
                        page_number=99,
                        event_type="discovery",
                        description="A hidden room is discovered.",
                    )
                ],
            )

    request = StoryEventExtractionRequest(page_number=5)

    with pytest.raises(StoryExtractionServiceError):
        asyncio.run(
            extract_page_story_events(
                request,
                IncorrectProvider(),
            )
        )


def test_provider_failure_is_handled():

    class FailingProvider:
        async def extract_events(self, request):
            raise StoryEventExtractionError(
                "Provider unavailable"
            )

    request = StoryEventExtractionRequest(page_number=5)

    with pytest.raises(StoryExtractionServiceError):
        asyncio.run(
            extract_page_story_events(
                request,
                FailingProvider(),
            )
        )