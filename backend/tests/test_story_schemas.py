
import pytest
from pydantic import ValidationError

from app.ai.schemas.story import (
    StoryEvent,
    DialogueLine,
    StoryLocation,
    PlotDevelopment,
    StoryEventExtractionRequest,
    StoryEventExtractionResponse,
    StoryTimelineResponse,
    StoryTimelineEntry,
)


def test_story_event_creation():
    event = StoryEvent(
        event_id="event-001",
        page_number=1,
        event_type="conflict",
        description="Two characters begin arguing.",
        participants=["Character A", "Character B"],
    )

    assert event.event_id == "event-001"
    assert event.page_number == 1
    assert event.panel_order is None
    assert event.participants == ["Character A", "Character B"]


def test_story_event_rejects_invalid_page():
    with pytest.raises(ValidationError):
        StoryEvent(
            event_id="event-001",
            page_number=0,
            event_type="conflict",
            description="Invalid event.",
        )


def test_dialogue_line_creation():
    dialogue = DialogueLine(
        dialogue_id="dialogue-001",
        page_number=2,
        panel_order=1,
        speaker="Character A",
        text="We need to leave now!",
        dialogue_type="spoken",
    )

    assert dialogue.speaker == "Character A"
    assert dialogue.text == "We need to leave now!"
    assert dialogue.dialogue_type == "spoken"


def test_dialogue_supports_narration():
    dialogue = DialogueLine(
        dialogue_id="dialogue-002",
        page_number=2,
        text="Several years earlier...",
        dialogue_type="narration",
    )

    assert dialogue.speaker is None
    assert dialogue.dialogue_type == "narration"


def test_dialogue_rejects_invalid_type():
    with pytest.raises(ValidationError):
        DialogueLine(
            dialogue_id="dialogue-003",
            page_number=1,
            text="Hello!",
            dialogue_type="invalid",
        )


def test_dialogue_rejects_empty_text():
    with pytest.raises(ValidationError):
        DialogueLine(
            dialogue_id="dialogue-004",
            page_number=1,
            text="",
        )


def test_story_location_creation():
    location = StoryLocation(
        location_id="location-001",
        name="Abandoned Laboratory",
        description="An old underground research facility.",
        first_appearance_page=3,
        evidence=["A laboratory sign is visible."],
    )

    assert location.name == "Abandoned Laboratory"
    assert location.first_appearance_page == 3


def test_story_location_rejects_invalid_page():
    with pytest.raises(ValidationError):
        StoryLocation(
            location_id="location-001",
            name="Laboratory",
            first_appearance_page=0,
        )


def test_plot_development_creation():
    development = PlotDevelopment(
        plot_development_id="plot-001",
        page_number=5,
        development_type="revelation",
        description="The protagonist discovers the hidden identity.",
        involved_characters=["Character A"],
        related_event_ids=["event-001"],
        status="ongoing",
    )

    assert development.development_type == "revelation"
    assert development.status == "ongoing"


def test_plot_development_rejects_invalid_type():
    with pytest.raises(ValidationError):
        PlotDevelopment(
            plot_development_id="plot-002",
            page_number=5,
            development_type="unknown_type",
            description="Invalid development.",
        )


def test_plot_development_rejects_invalid_status():
    with pytest.raises(ValidationError):
        PlotDevelopment(
            plot_development_id="plot-003",
            page_number=5,
            development_type="conflict",
            description="A conflict begins.",
            status="finished",
        )


def test_extraction_request_backward_compatibility():
    request = StoryEventExtractionRequest(
        page_number=4,
        scene_description="A character enters a room.",
        characters_detected=["Character A"],
    )

    assert request.page_number == 4
    assert request.scene_description
    assert request.panel_descriptions == []
    assert request.dialogue_candidates == []
    assert request.location_candidates == []
    assert request.plot_observations == []


def test_extraction_request_accepts_new_fields():
    request = StoryEventExtractionRequest(
        page_number=4,
        panel_descriptions=["A character opens a door."],
        dialogue_candidates=["Who is there?"],
        location_candidates=["Old mansion"],
        plot_observations=["A mysterious visitor arrives."],
    )

    assert len(request.panel_descriptions) == 1
    assert len(request.dialogue_candidates) == 1
    assert len(request.location_candidates) == 1
    assert len(request.plot_observations) == 1


def test_combined_extraction_response():
    response = StoryEventExtractionResponse(
        page_number=5,
        events=[
            StoryEvent(
                event_id="event-001",
                page_number=5,
                event_type="revelation",
                description="A secret is revealed.",
            )
        ],
        dialogues=[
            DialogueLine(
                dialogue_id="dialogue-001",
                page_number=5,
                speaker="Character A",
                text="I know the truth.",
            )
        ],
        locations=[
            StoryLocation(
                location_id="location-001",
                name="Secret Room",
                first_appearance_page=5,
            )
        ],
        plot_developments=[
            PlotDevelopment(
                plot_development_id="plot-001",
                page_number=5,
                development_type="revelation",
                description="The hidden truth is revealed.",
            )
        ],
    )

    assert len(response.events) == 1
    assert len(response.dialogues) == 1
    assert len(response.locations) == 1
    assert len(response.plot_developments) == 1


def test_extraction_response_defaults():
    response = StoryEventExtractionResponse(page_number=1)

    assert response.events == []
    assert response.dialogues == []
    assert response.locations == []
    assert response.plot_developments == []


def test_timeline_entries_default_to_list():
    response = StoryTimelineResponse(total_events=0)

    assert response.entries == []
    assert isinstance(response.entries, list)


def test_existing_timeline_entry_still_works():
    event = StoryEvent(
        event_id="event-001",
        page_number=1,
        event_type="introduction",
        description="The story begins.",
    )

    entry = StoryTimelineEntry(
        sequence_number=1,
        page_event_order=1,
        event=event,
    )

    assert entry.event.event_id == "event-001"
    assert entry.sequence_number == 1
