
import pytest

from app.ai.schemas.story import StoryEvent

from app.services.timeline_management import (
    TimelineManagementError,
    build_story_timeline,
)



def create_event(
    event_id,
    page_number,
    description=None,
):
    return StoryEvent(
        event_id=event_id,
        page_number=page_number,
        event_type="story_event",
        description=(
            description
            if description is not None
            else "Test story event"
        ),
        participants=[],
    )



def test_events_are_sorted_by_page_number():

    events = [
        create_event("event-003", 5),
        create_event("event-001", 1),
        create_event("event-002", 3),
    ]

    timeline = build_story_timeline(events)

    assert timeline.total_events == 3

    assert [
        entry.event.event_id
        for entry in timeline.entries
    ] == [
        "event-001",
        "event-002",
        "event-003",
    ]


def test_timeline_assigns_sequential_positions():

    events = [
        create_event("event-001", 1),
        create_event("event-002", 2),
        create_event("event-003", 3),
    ]

    timeline = build_story_timeline(events)

    assert [
        entry.sequence_number
        for entry in timeline.entries
    ] == [1, 2, 3]


def test_same_page_events_preserve_original_order():

    events = [
        create_event("event-002", 2),
        create_event("event-001", 2),
        create_event("event-003", 2),
    ]

    timeline = build_story_timeline(events)

    assert [
        entry.event.event_id
        for entry in timeline.entries
    ] == [
        "event-002",
        "event-001",
        "event-003",
    ]


def test_page_event_order_is_assigned_correctly():

    events = [
        create_event("event-001", 1),
        create_event("event-002", 2),
        create_event("event-003", 2),
        create_event("event-004", 2),
        create_event("event-005", 5),
    ]

    timeline = build_story_timeline(events)

    assert [
        entry.page_event_order
        for entry in timeline.entries
    ] == [1, 1, 2, 3, 1]


def test_timeline_tracks_first_and_last_pages():

    events = [
        create_event("event-001", 2),
        create_event("event-002", 8),
        create_event("event-003", 5),
    ]

    timeline = build_story_timeline(events)

    assert timeline.first_page == 2
    assert timeline.last_page == 8


def test_empty_events_return_empty_timeline():

    timeline = build_story_timeline([])

    assert timeline.total_events == 0
    assert timeline.first_page is None
    assert timeline.last_page is None
    assert timeline.entries == []


def test_duplicate_event_ids_are_rejected():

    events = [
        create_event("event-001", 1),
        create_event("event-001", 2),
    ]

    with pytest.raises(TimelineManagementError):
        build_story_timeline(events)


def test_empty_event_id_is_rejected():

    events = [
        create_event("", 1),
    ]

    with pytest.raises(TimelineManagementError):
        build_story_timeline(events)


def test_event_details_are_preserved():

    original_event = StoryEvent(
        event_id="event-001",
        page_number=3,
        event_type="discovery",
        description="The hero discovers a hidden room.",
        participants=["Hero"],
        location="Underground temple",
        significance="Reveals an important secret.",
        evidence=["A hidden door is opened."],
    )

    timeline = build_story_timeline([original_event])

    result = timeline.entries[0].event

    assert result.event_id == original_event.event_id
    assert result.description == original_event.description
    assert result.participants == ["Hero"]
    assert result.location == "Underground temple"
    assert result.significance == "Reveals an important secret."
    assert result.evidence == ["A hidden door is opened."]


def test_unsorted_events_with_multiple_same_pages():

    events = [
        create_event("event-004", 4),
        create_event("event-001", 1),
        create_event("event-003", 2),
        create_event("event-002", 1),
        create_event("event-005", 4),
    ]

    timeline = build_story_timeline(events)

    assert [
        entry.event.event_id
        for entry in timeline.entries
    ] == [
        "event-001",
        "event-002",
        "event-003",
        "event-004",
        "event-005",
    ]

    assert [
        entry.page_event_order
        for entry in timeline.entries
    ] == [1, 2, 1, 1, 2]
