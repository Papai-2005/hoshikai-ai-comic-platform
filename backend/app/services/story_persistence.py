
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.generated_story import (
    GeneratedStoryline,
    GeneratedChapterPlan,
)


class StoryPersistenceError(Exception):
    """Raised when generated story data cannot be persisted."""


def _serialize(value: Any) -> dict:
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if isinstance(value, dict):
        return value
    raise StoryPersistenceError(
        "Expected a Pydantic model or dictionary."
    )


def save_storyline(
    db: Session,
    *,
    request: Any,
    storyline: Any,
    provider: str,
    model: str,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
) -> GeneratedStoryline:
    request_data = _serialize(request)
    storyline_data = _serialize(storyline)

    record = GeneratedStoryline(
        comic_id=request_data.get("comic_id"),
        creation_mode=request_data["creation_mode"],
        content_mode=request_data["content_mode"],
        story_idea=request_data["story_idea"],
        request_data=request_data,
        storyline_data=storyline_data,
        provider=provider,
        model=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
    )

    db.add(record)
    db.flush()
    return record


def save_chapter_plan(
    db: Session,
    *,
    storyline_id: uuid.UUID,
    request: Any,
    chapter_plan: Any,
    provider: str,
    model: str,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
) -> GeneratedChapterPlan:
    storyline = db.get(GeneratedStoryline, storyline_id)

    if storyline is None:
        raise StoryPersistenceError("Storyline not found.")

    request_data = _serialize(request)
    plan_data = _serialize(chapter_plan)

    statement = select(GeneratedChapterPlan).where(
        GeneratedChapterPlan.storyline_id == storyline_id
    )
    existing_plan = db.scalar(statement)

    if existing_plan is None:
        existing_plan = GeneratedChapterPlan(
            storyline_id=storyline_id,
            request_data=request_data,
            chapter_plan_data=plan_data,
            provider=provider,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        db.add(existing_plan)
    else:
        # Regeneration replaces the current plan instead of
        # creating duplicate records for the same storyline.
        existing_plan.request_data = request_data
        existing_plan.chapter_plan_data = plan_data
        existing_plan.provider = provider
        existing_plan.model = model
        existing_plan.input_tokens = input_tokens
        existing_plan.output_tokens = output_tokens

    db.flush()
    return existing_plan


def get_saved_storyline(
    db: Session,
    storyline_id: uuid.UUID,
) -> GeneratedStoryline | None:
    return db.get(GeneratedStoryline, storyline_id)


def get_saved_chapter_plan(
    db: Session,
    storyline_id: uuid.UUID,
) -> GeneratedChapterPlan | None:
    statement = select(GeneratedChapterPlan).where(
        GeneratedChapterPlan.storyline_id == storyline_id
    )
    return db.scalar(statement)
