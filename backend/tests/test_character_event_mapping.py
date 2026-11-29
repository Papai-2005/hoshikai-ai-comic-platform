
import pytest

from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterProfile,
)
from app.ai.schemas.story import StoryEvent

from app.services.character_event_mapping import (
    map_story_events_to_characters,
    normalize_participant,
)


def create_character(
    character_id,
    label,
    name=None,
    aliases=None,
):
    return CharacterProfile(
        character_id=character_id,
        character_label=label,
        name=name,
        aliases=aliases or [],
        appearance=CharacterAppearance(),
        clothing=CharacterClothing(),
        first_appearance_page=1,
    )


def create_event(participants):
    return StoryEvent(
        event_id="event-001",
        page_number=5,
        event_type="story_event",
        description="A test story event.",
        participants=participants,
    )


def test_maps_character_using_character_label():

    character = create_character(
        "char-001",
        "Character_1",
        "Arjun",
    )

    event = create_event(["Character_1"])

    results = map_story_events_to_characters(
        [event],
        [character],
    )

    assert len(results) == 1
    assert len(results[0].mappings) == 1

    mapping = results[0].mappings[0]

    assert mapping.character_id == "char-001"
    assert mapping.character_label == "Character_1"
    assert mapping.matched_by == "character_label"


def test_maps_character_using_name():

    character = create_character(
        "char-001",
        "Character_1",
        "Arjun",
    )

    event = create_event(["Arjun"])

    results = map_story_events_to_characters(
        [event],
        [character],
    )

    assert results[0].mappings[0].character_id == "char-001"
    assert results[0].mappings[0].matched_by == "name"


def test_maps_character_using_alias():

    character = create_character(
        "char-001",
        "Character_1",
        "Arjun",
        ["The Hero", "Warrior"],
    )

    event = create_event(["Warrior"])

    results = map_story_events_to_characters(
        [event],
        [character],
    )

    assert results[0].mappings[0].character_id == "char-001"
    assert results[0].mappings[0].matched_by == "alias"


def test_unmatched_participant_is_recorded():

    event = create_event(["Unknown Person"])

    results = map_story_events_to_characters(
        [event],
        [],
    )

    assert results[0].mappings == []
    assert results[0].unmatched_participants == [
        "Unknown Person"
    ]


def test_ambiguous_alias_is_not_guessed():

    first = create_character(
        "char-001",
        "Character_1",
        "Arjun",
        ["Warrior"],
    )

    second = create_character(
        "char-002",
        "Character_2",
        "Rohan",
        ["Warrior"],
    )

    event = create_event(["Warrior"])

    results = map_story_events_to_characters(
        [event],
        [first, second],
    )

    assert results[0].mappings == []
    assert len(results[0].ambiguous_participants) == 1

    ambiguous = results[0].ambiguous_participants[0]

    assert ambiguous.participant_name == "Warrior"
    assert set(ambiguous.candidate_character_ids) == {
        "char-001",
        "char-002",
    }


def test_matching_is_case_insensitive():

    character = create_character(
        "char-001",
        "Character_1",
        "Arjun",
    )

    event = create_event(["ARJUN"])

    results = map_story_events_to_characters(
        [event],
        [character],
    )

    assert len(results[0].mappings) == 1
    assert results[0].mappings[0].character_id == "char-001"


def test_duplicate_participants_are_processed_once():

    character = create_character(
        "char-001",
        "Character_1",
        "Arjun",
    )

    event = create_event(["Arjun", "ARJUN", "Arjun"])

    results = map_story_events_to_characters(
        [event],
        [character],
    )

    assert len(results[0].mappings) == 1


def test_empty_participants_return_empty_mapping():

    character = create_character(
        "char-001",
        "Character_1",
        "Arjun",
    )

    event = create_event([])

    results = map_story_events_to_characters(
        [event],
        [character],
    )

    assert results[0].mappings == []
    assert results[0].unmatched_participants == []
    assert results[0].ambiguous_participants == []


def test_multiple_events_are_mapped_independently():

    character = create_character(
        "char-001",
        "Character_1",
        "Arjun",
    )

    first_event = create_event(["Arjun"])
    second_event = StoryEvent(
        event_id="event-002",
        page_number=6,
        event_type="discovery",
        description="A secret is discovered.",
        participants=["Unknown"],
    )

    results = map_story_events_to_characters(
        [first_event, second_event],
        [character],
    )

    assert len(results) == 2

    assert results[0].event_id == "event-001"
    assert len(results[0].mappings) == 1

    assert results[1].event_id == "event-002"
    assert results[1].unmatched_participants == ["Unknown"]


def test_normalize_participant():

    assert normalize_participant("  ARJUN  ") == "arjun"

    assert normalize_participant(
        "The   Great   Warrior"
    ) == "the great warrior"


def test_character_label_has_priority_over_alias():

    first = create_character(
        "char-001",
        "Warrior",
        "Arjun",
    )

    second = create_character(
        "char-002",
        "Character_2",
        "Rohan",
        ["Warrior"],
    )

    event = create_event(["Warrior"])

    results = map_story_events_to_characters(
        [event],
        [first, second],
    )

    assert len(results[0].mappings) == 1
    assert results[0].mappings[0].character_id == "char-001"
    assert results[0].mappings[0].matched_by == "character_label"
