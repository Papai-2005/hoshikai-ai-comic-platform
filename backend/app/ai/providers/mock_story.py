import uuid

from app.ai.schemas.story import (
    StoryEvent,
    StoryEventExtractionRequest,
    StoryEventExtractionResponse,
)
from app.ai.story_base import StoryEventExtractionProvider


class MockStoryProvider(StoryEventExtractionProvider):
    """Simulated story event extraction provider."""

    provider_name = "mock"

    async def extract_events(
        self,
        request: StoryEventExtractionRequest,
    ) -> StoryEventExtractionResponse:

        has_content = any([
            request.scene_description.strip(),
            request.extracted_text.strip(),
            request.actions_detected,
            request.additional_observations,
        ])

        events = []

        if has_content:
            evidence = []

            if request.scene_description.strip():
                evidence.append(request.scene_description)

            if request.extracted_text.strip():
                evidence.append(request.extracted_text)

            evidence.extend(request.actions_detected)
            evidence.extend(request.additional_observations)

            event = StoryEvent(
                event_id=str(uuid.uuid4()),
                page_number=request.page_number,
                event_type="general_event",
                description=(
                    "Mock event: story event extraction "
                    "will be performed by a real AI provider."
                ),
                participants=request.characters_detected,
                significance="Not evaluated by the mock provider.",
                evidence=evidence,
            )

            events.append(event)

        return StoryEventExtractionResponse(
            page_number=request.page_number,
            events=events,
        )