
import asyncio
import json

import pytest

from app.ai.base import AIProvider, AIProviderRequestError
from app.ai.schemas.chapter import (
    ChapterPlanGeneration,
    ChapterPlanResponse,
    ChapterPlanningRequest,
)
from app.ai.schemas.generation import (
    TextGenerationRequest,
    TextGenerationResponse,
)
from app.ai.schemas.story_generation import (
    StoryContentMode,
    StorylineDraft,
)
from app.services.chapter_planning import (
    ChapterPlanningError,
    build_chapter_planning_prompt,
    generate_chapter_plan,
    validate_chapter_plan,
)


class FakeChapterProvider(AIProvider):
    provider_name = "mock"

    def __init__(
        self,
        content: str = "",
        should_fail: bool = False,
    ):
        self.content = content
        self.should_fail = should_fail
        self.last_request = None

    async def generate_text(
        self,
        request: TextGenerationRequest,
    ) -> TextGenerationResponse:
        self.last_request = request

        if self.should_fail:
            raise AIProviderRequestError(
                "Simulated provider failure."
            )

        return TextGenerationResponse(
            content=self.content,
            provider="mock",
            model="mock-chapter-model",
            input_tokens=200,
            output_tokens=600,
        )


@pytest.fixture
def storyline():
    return StorylineDraft(
        title="The Sunken Kingdom",
        logline=(
            "An explorer discovers an ancient kingdom "
            "beneath the ocean."
        ),
        synopsis=(
            "An explorer discovers an ancient kingdom beneath "
            "the ocean and uncovers a secret that threatens "
            "both the underwater world and the surface."
        ),
        central_conflict=(
            "The explorer must decide whether to expose "
            "the kingdom's dangerous secret."
        ),
        themes=[
            "Discovery",
            "Responsibility",
        ],
        character_arcs=[],
        unresolved_threads_to_address=[
            "The origin of the kingdom."
        ],
        planned_ending=(
            "The explorer reveals the truth and protects "
            "both worlds."
        ),
        continuity_notes=[
            "Preserve the established underwater geography."
        ],
        content_mode=StoryContentMode.GENERAL,
    )


@pytest.fixture
def chapter_data():
    return {
        "storyline_title": "The Sunken Kingdom",
        "content_mode": "general",
        "total_chapters": 2,
        "chapters": [
            {
                "chapter_number": 1,
                "title": "Beneath the Waves",
                "summary": (
                    "An explorer discovers a hidden entrance "
                    "to an ancient underwater kingdom."
                ),
                "opening": (
                    "The explorer begins a deep-sea expedition "
                    "after discovering an unusual map."
                ),
                "middle": (
                    "She finds a mysterious structure and "
                    "discovers signs of an ancient civilization."
                ),
                "ending": (
                    "She opens a sealed entrance and sees "
                    "the lights of a forgotten city."
                ),
                "character_appearances": ["Aria"],
                "character_developments": [],
                "key_events": [
                    "Aria begins the expedition.",
                    "Aria discovers the hidden entrance.",
                ],
                "unresolved_threads": [
                    "Who built the underwater city?"
                ],
                "cliffhanger": "A mysterious light appears.",
                "continuity_from_previous": [],
                "continuity_to_next": [
                    "Aria has entered the underwater city."
                ],
            },
            {
                "chapter_number": 2,
                "title": "The Forgotten City",
                "summary": (
                    "Aria explores the ancient city and "
                    "discovers evidence of its destruction."
                ),
                "opening": (
                    "Aria enters the forgotten city and "
                    "examines its abandoned streets."
                ),
                "middle": (
                    "She discovers records describing "
                    "a conflict that destroyed the kingdom."
                ),
                "ending": (
                    "Aria realizes the kingdom's secret "
                    "could threaten the surface world."
                ),
                "character_appearances": ["Aria"],
                "character_developments": [],
                "key_events": [
                    "Aria explores the ancient city.",
                    "Aria discovers the kingdom's history.",
                ],
                "unresolved_threads": [
                    "What caused the kingdom's destruction?"
                ],
                "cliffhanger": None,
                "continuity_from_previous": [
                    "Aria continues exploring the city."
                ],
                "continuity_to_next": [],
            },
        ],
        "overall_continuity_notes": [
            "The second chapter continues directly from the first."
        ],
    }


@pytest.fixture
def planning_request(storyline):
    return ChapterPlanningRequest(
        storyline=storyline,
        chapter_count=2,
        language="English",
    )


@pytest.fixture
def valid_response(chapter_data):
    generated_plan = ChapterPlanGeneration.model_validate(
        chapter_data
    )

    return ChapterPlanResponse(
        **generated_plan.model_dump(),
        provider="mock",
        model="mock-chapter-model",
        input_tokens=200,
        output_tokens=600,
    )


def test_build_chapter_prompt(planning_request):
    prompt = build_chapter_planning_prompt(
        planning_request
    )

    assert len(prompt.messages) == 2
    assert prompt.messages[0].role == "system"
    assert prompt.messages[1].role == "user"
    assert prompt.temperature == 0.7
    assert prompt.max_output_tokens == 8000


def test_prompt_contains_storyline(planning_request):
    prompt = build_chapter_planning_prompt(
        planning_request
    )

    assert "The Sunken Kingdom" in prompt.messages[1].content
    assert "requested_chapter_count" in prompt.messages[1].content


def test_prompt_contains_output_schema(planning_request):
    prompt = build_chapter_planning_prompt(
        planning_request
    )

    assert "chapter_number" in prompt.messages[1].content
    assert "continuity_from_previous" in prompt.messages[1].content


def test_valid_chapter_plan(valid_response, planning_request):
    result = validate_chapter_plan(
        valid_response,
        planning_request,
    )

    assert result.total_chapters == 2
    assert result.chapters[0].chapter_number == 1
    assert result.chapters[1].chapter_number == 2


def test_wrong_total_chapters_is_rejected(
    valid_response,
    planning_request,
):
    valid_response.total_chapters = 3

    with pytest.raises(ChapterPlanningError):
        validate_chapter_plan(
            valid_response,
            planning_request,
        )


def test_missing_chapter_is_rejected(
    valid_response,
    planning_request,
):
    valid_response.chapters.pop()

    with pytest.raises(ChapterPlanningError):
        validate_chapter_plan(
            valid_response,
            planning_request,
        )


def test_non_sequential_chapter_numbers_are_rejected(
    valid_response,
    planning_request,
):
    valid_response.chapters[0].chapter_number = 2
    valid_response.chapters[1].chapter_number = 1

    with pytest.raises(ChapterPlanningError):
        validate_chapter_plan(
            valid_response,
            planning_request,
        )


def test_duplicate_chapter_titles_are_rejected(
    valid_response,
    planning_request,
):
    valid_response.chapters[1].title = (
        valid_response.chapters[0].title
    )

    with pytest.raises(ChapterPlanningError):
        validate_chapter_plan(
            valid_response,
            planning_request,
        )


def test_wrong_storyline_title_is_rejected(
    valid_response,
    planning_request,
):
    valid_response.storyline_title = "Different Story"

    with pytest.raises(ChapterPlanningError):
        validate_chapter_plan(
            valid_response,
            planning_request,
        )


def test_wrong_content_mode_is_rejected(
    valid_response,
    planning_request,
):
    valid_response.content_mode = StoryContentMode.ADULT_18_PLUS

    with pytest.raises(ChapterPlanningError):
        validate_chapter_plan(
            valid_response,
            planning_request,
        )


def test_successful_chapter_generation(
    planning_request,
    chapter_data,
):
    provider = FakeChapterProvider(
        content=json.dumps(chapter_data)
    )

    result = asyncio.run(
        generate_chapter_plan(
            request=planning_request,
            provider=provider,
        )
    )

    assert result.total_chapters == 2
    assert result.chapters[0].title == "Beneath the Waves"
    assert result.provider == "mock"
    assert result.model == "mock-chapter-model"
    assert result.input_tokens == 200
    assert result.output_tokens == 600


def test_provider_failure_is_handled(planning_request):
    provider = FakeChapterProvider(
        should_fail=True
    )

    with pytest.raises(ChapterPlanningError):
        asyncio.run(
            generate_chapter_plan(
                request=planning_request,
                provider=provider,
            )
        )


def test_invalid_json_is_rejected(planning_request):
    provider = FakeChapterProvider(
        content="This is not JSON."
    )

    with pytest.raises(ChapterPlanningError):
        asyncio.run(
            generate_chapter_plan(
                request=planning_request,
                provider=provider,
            )
        )


def test_invalid_chapter_structure_is_rejected(
    planning_request,
):
    provider = FakeChapterProvider(
        content=json.dumps(
            {
                "storyline_title": "The Sunken Kingdom",
                "total_chapters": 2,
                "chapters": [],
            }
        )
    )

    with pytest.raises(ChapterPlanningError):
        asyncio.run(
            generate_chapter_plan(
                request=planning_request,
                provider=provider,
            )
        )


def test_wrong_chapter_count_from_ai_is_rejected(
    planning_request,
    chapter_data,
):
    chapter_data["chapters"].pop()
    chapter_data["total_chapters"] = 1

    provider = FakeChapterProvider(
        content=json.dumps(chapter_data)
    )

    with pytest.raises(ChapterPlanningError):
        asyncio.run(
            generate_chapter_plan(
                request=planning_request,
                provider=provider,
            )
        )


def test_adult_content_classification_is_preserved(
    storyline,
    chapter_data,
):
    storyline.content_mode = StoryContentMode.ADULT_18_PLUS

    request = ChapterPlanningRequest(
        storyline=storyline,
        chapter_count=2,
    )

    chapter_data["content_mode"] = "adult_18_plus"

    provider = FakeChapterProvider(
        content=json.dumps(chapter_data)
    )

    result = asyncio.run(
        generate_chapter_plan(
            request=request,
            provider=provider,
        )
    )

    assert result.content_mode == StoryContentMode.ADULT_18_PLUS


def test_chapter_plan_schema_rejects_empty_key_events(
    chapter_data,
):
    chapter_data["chapters"][0]["key_events"] = []

    with pytest.raises(Exception):
        ChapterPlanGeneration.model_validate(chapter_data)
