from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.ai.schemas.story_generation import (
    CharacterArc,
    StoryContentMode,
    StoryCreationMode,
    StoryGenerationContext,
    StoryGenerationRequest,
    StorylineDraft,
    StorylineGenerationResponse,
)


@pytest.fixture
def comic_id():
    return uuid4()


@pytest.fixture
def original_request():
    return StoryGenerationRequest(
        story_idea=(
            "A young explorer discovers an abandoned "
            "city beneath the ocean."
        ),
        chapter_count=5,
        genres=["Fantasy", "Adventure"],
        tone="Mysterious",
    )


@pytest.fixture
def valid_storyline():
    return StorylineDraft(
        title="The Sunken Kingdom",
        logline=(
            "An explorer discovers an ancient civilization "
            "hidden beneath the ocean."
        ),
        synopsis=(
            "A young explorer discovers a forgotten kingdom "
            "beneath the sea and uncovers a mystery that "
            "could change the surface world forever."
        ),
        central_conflict=(
            "The explorer must decide whether to reveal "
            "the kingdom's existence or protect its secrets."
        ),
        themes=[
            "Discovery",
            "Responsibility",
        ],
        character_arcs=[
            CharacterArc(
                character_name="Aria",
                starting_state="An inexperienced explorer.",
                intended_development=(
                    "Learns to accept responsibility "
                    "for her discoveries."
                ),
                ending_state=(
                    "Becomes a responsible explorer."
                ),
            )
        ],
        unresolved_threads_to_address=[
            "The origin of the ancient kingdom."
        ],
        planned_ending=(
            "Aria discovers the truth and makes "
            "a difficult decision."
        ),
        continuity_notes=[
            "Preserve the established geography."
        ],
        content_mode=StoryContentMode.GENERAL,
    )


def test_valid_original_story_request(original_request):
    assert (
        original_request.creation_mode
        == StoryCreationMode.ORIGINAL
    )
    assert original_request.chapter_count == 5
    assert len(original_request.genres) == 2


def test_valid_continuation_request(comic_id):
    request = StoryGenerationRequest(
        story_idea=(
            "Continue the story after the final battle."
        ),
        creation_mode=StoryCreationMode.CONTINUATION,
        comic_id=comic_id,
        chapter_count=3,
    )

    assert request.comic_id == comic_id
    assert (
        request.creation_mode
        == StoryCreationMode.CONTINUATION
    )


def test_continuation_requires_comic_id():
    with pytest.raises(ValidationError):
        StoryGenerationRequest(
            story_idea=(
                "Continue the story after the final battle."
            ),
            creation_mode=StoryCreationMode.CONTINUATION,
        )


@pytest.mark.parametrize(
    "chapter_count",
    [0, 51, -1],
)
def test_invalid_chapter_count(chapter_count):
    with pytest.raises(ValidationError):
        StoryGenerationRequest(
            story_idea=(
                "A detective investigates a mysterious case."
            ),
            chapter_count=chapter_count,
        )


def test_story_idea_is_trimmed():
    request = StoryGenerationRequest(
        story_idea=(
            "  A detective investigates a mysterious case.  "
        )
    )

    assert request.story_idea == (
        "A detective investigates a mysterious case."
    )


def test_empty_story_idea_is_rejected():
    with pytest.raises(ValidationError):
        StoryGenerationRequest(
            story_idea="          "
        )


def test_duplicate_genres_are_removed():
    request = StoryGenerationRequest(
        story_idea=(
            "A detective investigates a mysterious case."
        ),
        genres=[
            "Mystery",
            "Mystery",
            "Thriller",
        ],
    )

    assert request.genres == [
        "Mystery",
        "Thriller",
    ]


def test_empty_genre_is_rejected():
    with pytest.raises(ValidationError):
        StoryGenerationRequest(
            story_idea=(
                "A detective investigates a mysterious case."
            ),
            genres=["Mystery", "  "],
        )


def test_adult_content_mode_is_supported():
    request = StoryGenerationRequest(
        story_idea=(
            "An adult fantasy story about two rival kingdoms."
        ),
        content_mode=StoryContentMode.ADULT_18_PLUS,
    )

    assert request.content_mode == (
        StoryContentMode.ADULT_18_PLUS
    )


def test_optional_instructions_are_normalized():
    request = StoryGenerationRequest(
        story_idea=(
            "A detective investigates a mysterious case."
        ),
        additional_instructions="   ",
    )

    assert request.additional_instructions is None


def test_story_generation_context(comic_id):
    context = StoryGenerationContext(
        comic_id=comic_id,
        summary="The hero discovers an ancient secret.",
        key_facts=[
            {
                "event_id": "event-001",
                "description": "The hero enters the temple.",
            }
        ],
        unresolved_threads=[
            "The origin of the ancient secret."
        ],
        current_story_state={
            "location": "Ancient temple",
        },
        last_analyzed_page=20,
    )

    assert context.comic_id == comic_id
    assert context.last_analyzed_page == 20
    assert len(context.key_facts) == 1


def test_negative_last_analyzed_page_is_rejected(comic_id):
    with pytest.raises(ValidationError):
        StoryGenerationContext(
            comic_id=comic_id,
            last_analyzed_page=-1,
        )


def test_valid_character_arc():
    arc = CharacterArc(
        character_name="Aria",
        starting_state="An inexperienced explorer.",
        intended_development=(
            "Learns to accept responsibility."
        ),
        ending_state="A confident leader.",
    )

    assert arc.character_name == "Aria"


def test_valid_storyline_draft(valid_storyline):
    assert valid_storyline.title == "The Sunken Kingdom"
    assert len(valid_storyline.character_arcs) == 1


def test_valid_generation_response(valid_storyline):
    response = StorylineGenerationResponse(
        storyline=valid_storyline,
        provider="openai",
        model="gpt-4.1-mini",
        input_tokens=500,
        output_tokens=800,
    )

    assert response.provider == "openai"
    assert response.output_tokens == 800


def test_negative_token_count_is_rejected(valid_storyline):
    with pytest.raises(ValidationError):
        StorylineGenerationResponse(
            storyline=valid_storyline,
            provider="openai",
            model="gpt-4.1-mini",
            input_tokens=-1,
        )