import asyncio

import pytest

from app.ai.schemas.story import (
    DialogueLine,
    PlotDevelopment,
    StoryEvent,
    StoryEventExtractionRequest,
    StoryEventExtractionResponse,
    StoryLocation,
)
from app.ai.story_base import StoryEventExtractionError
from app.services.comic_story_extraction import (
    ComicStoryExtractionError,
    extract_comic_story,
)


class FakeStoryProvider:
    provider_name = "fake"

    def __init__(self, responses=None, failing_pages=None):
        self.responses = responses or {}
        self.failing_pages = failing_pages or []
        self.calls = []

    async def extract_events(self, request):
        self.calls.append(request.page_number)

        if request.page_number in self.failing_pages:
            raise StoryEventExtractionError(
                "Simulated provider failure."
            )

        return self.responses[request.page_number]


def create_request(page_number):
    return StoryEventExtractionRequest(
        page_number=page_number,
        scene_description=f"Scene on page {page_number}",
        extracted_text=f"Text on page {page_number}",
        characters_detected=[],
        actions_detected=[],
        additional_observations=[],
    )


def create_response(
    page_number,
    events=None,
    dialogues=None,
    locations=None,
    plot_developments=None,
):
    return StoryEventExtractionResponse(
        page_number=page_number,
        events=events or [],
        dialogues=dialogues or [],
        locations=locations or [],
        plot_developments=plot_developments or [],
    )


def create_event(event_id, page_number, description):
    return StoryEvent(
        event_id=event_id,
        page_number=page_number,
        event_type="story_event",
        description=description,
        participants=[],
        evidence=[],
    )


def test_empty_input_returns_empty_result():
    provider = FakeStoryProvider()

    result = asyncio.run(
        extract_comic_story([], provider)
    )

    assert result.total_pages == 0
    assert result.processed_pages == []
    assert result.events == []
    assert provider.calls == []


def test_pages_are_processed_in_ascending_order():
    provider = FakeStoryProvider(
        responses={
            1: create_response(1),
            2: create_response(2),
            3: create_response(3),
        }
    )

    requests = [
        create_request(3),
        create_request(1),
        create_request(2),
    ]

    result = asyncio.run(
        extract_comic_story(requests, provider)
    )

    assert provider.calls == [1, 2, 3]
    assert result.processed_pages == [1, 2, 3]
    assert result.total_pages == 3


def test_events_from_all_pages_are_aggregated():
    provider = FakeStoryProvider(
        responses={
            1: create_response(
                1,
                events=[
                    create_event(
                        "event-001",
                        1,
                        "The hero enters the village.",
                    )
                ],
            ),
            2: create_response(
                2,
                events=[
                    create_event(
                        "event-002",
                        2,
                        "The hero meets the guardian.",
                    )
                ],
            ),
        }
    )

    result = asyncio.run(
        extract_comic_story(
            [create_request(1), create_request(2)],
            provider,
        )
    )

    assert len(result.events) == 2
    assert result.events[0].event_id == "event-001"
    assert result.events[1].event_id == "event-002"


def test_dialogue_is_aggregated():
    dialogue = DialogueLine(
        dialogue_id="dialogue-001",
        page_number=1,
        panel_order=1,
        speaker="Hero",
        text="Where am I?",
        dialogue_type="spoken",
        evidence=["Panel 1"],
    )

    provider = FakeStoryProvider(
        responses={
            1: create_response(
                1,
                dialogues=[dialogue],
            )
        }
    )

    result = asyncio.run(
        extract_comic_story([create_request(1)], provider)
    )

    assert len(result.dialogues) == 1
    assert result.dialogues[0].text == "Where am I?"


def test_repeated_locations_are_merged():
    first = StoryLocation(
        location_id="location-001",
        name="Village",
        description="A small village.",
        first_appearance_page=1,
        evidence=["Page 1"],
    )

    repeated = StoryLocation(
        location_id="location-001",
        name="Village",
        description="A small village.",
        first_appearance_page=2,
        evidence=["Page 2"],
    )

    provider = FakeStoryProvider(
        responses={
            1: create_response(1, locations=[first]),
            2: create_response(2, locations=[repeated]),
        }
    )

    result = asyncio.run(
        extract_comic_story(
            [create_request(1), create_request(2)],
            provider,
        )
    )

    assert len(result.locations) == 1
    assert result.locations[0].first_appearance_page == 1
    assert result.locations[0].evidence == [
        "Page 1",
        "Page 2",
    ]


def test_duplicate_event_ids_raise_error():
    provider = FakeStoryProvider(
        responses={
            1: create_response(
                1,
                events=[
                    create_event("duplicate", 1, "First event")
                ],
            ),
            2: create_response(
                2,
                events=[
                    create_event("duplicate", 2, "Second event")
                ],
            ),
        }
    )

    with pytest.raises(
        ComicStoryExtractionError,
        match="Duplicate event ID",
    ):
        asyncio.run(
            extract_comic_story(
                [create_request(1), create_request(2)],
                provider,
            )
        )


def test_duplicate_page_numbers_are_rejected():
    provider = FakeStoryProvider()

    with pytest.raises(
        ComicStoryExtractionError,
        match="Duplicate page numbers",
    ):
        asyncio.run(
            extract_comic_story(
                [create_request(1), create_request(1)],
                provider,
            )
        )

    assert provider.calls == []


def test_provider_failure_aborts_complete_extraction():
    provider = FakeStoryProvider(
        responses={
            1: create_response(1),
            2: create_response(2),
        },
        failing_pages=[2],
    )

    with pytest.raises(ComicStoryExtractionError):
        asyncio.run(
            extract_comic_story(
                [
                    create_request(1),
                    create_request(2),
                ],
                provider,
            )
        )

    assert provider.calls == [1, 2]


def test_plot_developments_are_aggregated():
    development = PlotDevelopment(
        plot_development_id="plot-001",
        page_number=1,
        development_type="revelation",
        description="The guardian reveals the secret.",
        involved_characters=["Guardian"],
        related_event_ids=[],
        status="ongoing",
        evidence=["Page 1"],
    )

    provider = FakeStoryProvider(
        responses={
            1: create_response(
                1,
                plot_developments=[development],
            )
        }
    )

    result = asyncio.run(
        extract_comic_story([create_request(1)], provider)
    )

    assert len(result.plot_developments) == 1
    assert (
        result.plot_developments[0].development_type
        == "revelation"
    )


def test_events_are_sorted_chronologically():
    provider = FakeStoryProvider(
        responses={
            1: create_response(
                1,
                events=[
                    create_event("event-001", 1, "First")
                ],
            ),
            2: create_response(
                2,
                events=[
                    create_event("event-002", 2, "Second")
                ],
            ),
        }
    )

    result = asyncio.run(
        extract_comic_story(
            [create_request(2), create_request(1)],
            provider,
        )
    )

    assert [
        event.page_number for event in result.events
    ] == [1, 2]