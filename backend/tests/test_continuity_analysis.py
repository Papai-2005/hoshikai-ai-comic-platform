
from app.ai.schemas.story import (
    AmbiguousCharacterMatch,
    CharacterEventMappingResult,
    StoryEvent,
)
from app.services.continuity_analysis import (
    analyze_story_continuity,
)


def create_event(
    event_id,
    page_number,
    description="A character enters the room.",
    significance="",
    participants=None,
):
    return StoryEvent(
        event_id=event_id,
        page_number=page_number,
        event_type="story_event",
        description=description,
        significance=significance,
        participants=participants or [],
    )


def test_empty_events_return_empty_analysis():
    result = analyze_story_continuity([])

    assert result.total_events == 0
    assert result.issues == []
    assert result.potential_unresolved_threads == []


def test_normal_events_have_no_continuity_issues():
    events = [
        create_event("event-001", 1),
        create_event("event-002", 2),
    ]

    result = analyze_story_continuity(events)

    assert result.total_events == 2
    assert result.issues == []


def test_duplicate_event_ids_are_reported():
    events = [
        create_event("event-001", 1),
        create_event("event-001", 2),
    ]

    result = analyze_story_continuity(events)

    assert any(
        issue.issue_type == "duplicate_event_id"
        for issue in result.issues
    )


def test_events_in_decreasing_page_order_are_reported():
    events = [
        create_event("event-001", 5),
        create_event("event-002", 2),
    ]

    result = analyze_story_continuity(events)

    assert any(
        issue.issue_type == "event_page_order"
        for issue in result.issues
    )


def test_alive_dead_contradiction_is_detected():
    events = [
        create_event(
            "event-001",
            1,
            description="Aria is alive.",
        ),
        create_event(
            "event-002",
            5,
            description="Aria is dead.",
        ),
    ]

    result = analyze_story_continuity(events)

    contradictions = [
        issue
        for issue in result.issues
        if issue.issue_type
        == "possible_character_status_contradiction"
    ]

    assert len(contradictions) == 1
    assert contradictions[0].event_ids == [
        "event-001",
        "event-002",
    ]


def test_different_characters_do_not_create_status_conflicts():
    events = [
        create_event(
            "event-001",
            1,
            description="Aria is alive.",
        ),
        create_event(
            "event-002",
            2,
            description="Mira is dead.",
        ),
    ]

    result = analyze_story_continuity(events)

    assert not any(
        issue.issue_type
        == "possible_character_status_contradiction"
        for issue in result.issues
    )


def test_unresolved_story_thread_is_detected():
    events = [
        create_event(
            "event-001",
            3,
            description="The mystery of the missing crown remains.",
        ),
    ]

    result = analyze_story_continuity(events)

    assert len(result.potential_unresolved_threads) == 1
    assert any(
        issue.issue_type == "potential_unresolved_thread"
        for issue in result.issues
    )


def test_resolved_neutral_event_does_not_create_thread():
    events = [
        create_event(
            "event-001",
            3,
            description="The hero returns home.",
        ),
    ]

    result = analyze_story_continuity(events)

    assert result.potential_unresolved_threads == []


def test_unmatched_character_mapping_is_reported():
    mapping = CharacterEventMappingResult(
        event_id="event-001",
        page_number=2,
        mappings=[],
        unmatched_participants=["Unknown Stranger"],
        ambiguous_participants=[],
    )

    result = analyze_story_continuity(
        [create_event("event-001", 2)],
        mapping_results=[mapping],
    )

    assert any(
        issue.issue_type == "unmatched_character"
        for issue in result.issues
    )


def test_ambiguous_character_mapping_is_reported():
    ambiguous = AmbiguousCharacterMatch(
        participant_name="Alex",
        candidate_character_ids=["character-1", "character-2"],
        candidate_character_labels=["Character_1", "Character_2"],
    )

    mapping = CharacterEventMappingResult(
        event_id="event-001",
        page_number=2,
        mappings=[],
        unmatched_participants=[],
        ambiguous_participants=[ambiguous],
    )

    result = analyze_story_continuity(
        [create_event("event-001", 2)],
        mapping_results=[mapping],
    )

    assert any(
        issue.issue_type == "ambiguous_character"
        for issue in result.issues
    )


def test_analysis_preserves_total_event_count():
    events = [
        create_event("event-001", 1),
        create_event("event-002", 2),
        create_event("event-003", 3),
    ]

    result = analyze_story_continuity(events)

    assert result.total_events == 3


def test_multiple_issues_can_be_reported_together():
    events = [
        create_event(
            "event-001",
            5,
            description="Aria is alive. The mystery remains.",
        ),
        create_event(
            "event-002",
            2,
            description="Aria is dead.",
        ),
    ]

    result = analyze_story_continuity(events)

    issue_types = {
        issue.issue_type
        for issue in result.issues
    }

    assert "event_page_order" in issue_types
    assert "possible_character_status_contradiction" in issue_types
    assert "potential_unresolved_thread" in issue_types
