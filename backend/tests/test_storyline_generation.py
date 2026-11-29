import asyncio
import json
import uuid

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from pydantic import ValidationError

from app.ai.base import (
    AIProvider,
    AIProviderRequestError,
)
from app.ai.schemas.generation import (
    TextGenerationRequest,
    TextGenerationResponse,
)
from app.ai.schemas.story_generation import (
    StoryContentMode,
    StoryCreationMode,
    StoryGenerationRequest,
    StorylineDraft,
)
from app.models.comic import Comic
from app.models.story_memory import StoryMemory
from app.services.story_context import (
    StoryContextError,
    load_story_generation_context,
)
from app.services.storyline_generation import (
    StorylineGenerationError,
    build_storyline_prompt,
    generate_storyline,
)


class FakeAIProvider(AIProvider):
    provider_name = "mock"

    def __init__(
        self,
        content: str | None = None,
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
            content=self.content or "",
            provider="mock",
            model="mock-story-model",
            input_tokens=100,
            output_tokens=300,
        )


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")

    Comic.__table__.create(engine)
    StoryMemory.__table__.create(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def comic_id(db_session):
    comic_id = uuid.uuid4()

    comic = Comic(
        id=comic_id,
        title="Test Comic",
        original_filename="test.pdf",
        stored_filename="test-stored.pdf",
        storage_path="uploads/test-stored.pdf",
        file_type="pdf",
        mime_type="application/pdf",
        file_size_bytes=1024,
        page_count=10,
        processing_status="completed",
    )

    db_session.add(comic)
    db_session.flush()

    memory = StoryMemory(
        comic_id=comic_id,
        summary="A hero discovers an ancient secret.",
        key_facts=[
            {
                "event_id": "event-001",
                "description": "The hero enters an ancient temple.",
            }
        ],
        unresolved_threads=[
            "Who created the ancient temple?"
        ],
        current_story_state={
            "location": "Ancient temple",
            "hero_status": "Alive",
        },
        last_analyzed_page=10,
    )

    db_session.add(memory)
    db_session.commit()

    return comic_id


@pytest.fixture
def valid_storyline_json():
    storyline = StorylineDraft(
        title="The Lost Kingdom",
        logline=(
            "A young explorer discovers a forgotten "
            "kingdom beneath the ocean."
        ),
        synopsis=(
            "A young explorer discovers a forgotten kingdom "
            "beneath the sea. Her discovery reveals an ancient "
            "conflict that could change the world."
        ),
        central_conflict=(
            "The explorer must decide whether to reveal "
            "the kingdom's existence."
        ),
        themes=[
            "Discovery",
            "Responsibility",
        ],
        character_arcs=[],
        unresolved_threads_to_address=[
            "The origin of the ancient kingdom."
        ],
        planned_ending=(
            "The explorer discovers the truth and makes "
            "a difficult decision."
        ),
        continuity_notes=[
            "Preserve the established story geography."
        ],
        content_mode=StoryContentMode.GENERAL,
    )

    return storyline.model_dump_json()


@pytest.fixture
def original_request():
    return StoryGenerationRequest(
        story_idea=(
            "A young explorer discovers a lost kingdom "
            "beneath the ocean."
        ),
        chapter_count=5,
        genres=["Fantasy", "Adventure"],
        tone="Mysterious",
    )


def test_build_storyline_prompt(original_request):
    prompt = build_storyline_prompt(original_request)

    assert len(prompt.messages) == 2
    assert prompt.messages[0].role == "system"
    assert prompt.messages[1].role == "user"
    assert prompt.temperature == 0.7
    assert prompt.max_output_tokens == 6000


def test_prompt_contains_story_idea(original_request):
    prompt = build_storyline_prompt(original_request)

    assert (
        original_request.story_idea
        in prompt.messages[1].content
    )


def test_prompt_contains_output_schema(original_request):
    prompt = build_storyline_prompt(original_request)

    assert "StorylineDraft" in prompt.messages[1].content
    assert "planned_ending" in prompt.messages[1].content


def test_load_story_context(db_session, comic_id):
    context = load_story_generation_context(
        db_session,
        comic_id,
    )

    assert context.comic_id == comic_id
    assert context.last_analyzed_page == 10
    assert "ancient secret" in context.summary.lower()
    assert len(context.key_facts) == 1
    assert len(context.unresolved_threads) == 1


def test_missing_story_context_raises_error(db_session):
    with pytest.raises(StoryContextError):
        load_story_generation_context(
            db_session,
            uuid.uuid4(),
        )


def test_prompt_includes_existing_story_context(
    original_request,
    comic_id,
):
    from app.ai.schemas.story_generation import (
        StoryGenerationContext,
    )

    context = StoryGenerationContext(
        comic_id=comic_id,
        summary="The hero discovered an ancient temple.",
        unresolved_threads=[
            "Who created the temple?"
        ],
        last_analyzed_page=10,
    )

    prompt = build_storyline_prompt(
        original_request,
        context,
    )

    assert "ancient temple" in prompt.messages[1].content
    assert "Who created the temple?" in prompt.messages[1].content


def test_original_story_generation(
    original_request,
    valid_storyline_json,
):
    provider = FakeAIProvider(
        content=valid_storyline_json
    )

    result = asyncio.run(
        generate_storyline(
            request=original_request,
            provider=provider,
        )
    )

    assert result.storyline.title == "The Lost Kingdom"
    assert result.provider == "mock"
    assert result.model == "mock-story-model"
    assert result.input_tokens == 100
    assert result.output_tokens == 300


def test_continuation_uses_existing_story_memory(
    db_session,
    comic_id,
    valid_storyline_json,
):
    request = StoryGenerationRequest(
        story_idea=(
            "Continue the adventure after the hero "
            "discovers the ancient temple."
        ),
        creation_mode=StoryCreationMode.CONTINUATION,
        comic_id=comic_id,
        chapter_count=3,
    )

    provider = FakeAIProvider(
        content=valid_storyline_json
    )

    result = asyncio.run(
        generate_storyline(
            request=request,
            provider=provider,
            db=db_session,
        )
    )

    assert result.storyline.title == "The Lost Kingdom"
    assert "ancient temple" in provider.last_request.messages[1].content


def test_continuation_without_database_fails(
    comic_id,
    valid_storyline_json,
):
    request = StoryGenerationRequest(
        story_idea=(
            "Continue the story after the final battle."
        ),
        creation_mode=StoryCreationMode.CONTINUATION,
        comic_id=comic_id,
    )

    provider = FakeAIProvider(
        content=valid_storyline_json
    )

    with pytest.raises(StorylineGenerationError):
        asyncio.run(
            generate_storyline(
                request=request,
                provider=provider,
            )
        )


def test_continuation_without_memory_fails(db_session):
    request = StoryGenerationRequest(
        story_idea=(
            "Continue the story after the final battle."
        ),
        creation_mode=StoryCreationMode.CONTINUATION,
        comic_id=uuid.uuid4(),
    )

    provider = FakeAIProvider()

    with pytest.raises(StorylineGenerationError):
        asyncio.run(
            generate_storyline(
                request=request,
                provider=provider,
                db=db_session,
            )
        )


def test_provider_failure_is_handled(original_request):
    provider = FakeAIProvider(
        should_fail=True
    )

    with pytest.raises(StorylineGenerationError):
        asyncio.run(
            generate_storyline(
                request=original_request,
                provider=provider,
            )
        )


def test_invalid_json_is_handled(original_request):
    provider = FakeAIProvider(
        content="This is not valid JSON."
    )

    with pytest.raises(StorylineGenerationError):
        asyncio.run(
            generate_storyline(
                request=original_request,
                provider=provider,
            )
        )


def test_invalid_storyline_structure_is_handled(
    original_request,
):
    provider = FakeAIProvider(
        content=json.dumps(
            {
                "title": "Incomplete Story",
                "synopsis": "Missing required fields.",
            }
        )
    )

    with pytest.raises(StorylineGenerationError):
        asyncio.run(
            generate_storyline(
                request=original_request,
                provider=provider,
            )
        )


def test_content_mode_mismatch_is_rejected(
    original_request,
    valid_storyline_json,
):
    provider = FakeAIProvider(
        content=valid_storyline_json
    )

    request = original_request.model_copy(
        update={
            "content_mode": StoryContentMode.ADULT_18_PLUS
        }
    )

    with pytest.raises(StorylineGenerationError):
        asyncio.run(
            generate_storyline(
                request=request,
                provider=provider,
            )
        )


def test_storyline_is_not_saved_during_phase_42(
    db_session,
    original_request,
    valid_storyline_json,
):
    provider = FakeAIProvider(
        content=valid_storyline_json
    )

    asyncio.run(
        generate_storyline(
            request=original_request,
            provider=provider,
            db=db_session,
        )
    )

    assert db_session.query(StoryMemory).count() == 0