from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.schemas.story_generation import (
    StoryGenerationContext,
)
from app.models.story_memory import StoryMemory


class StoryContextError(Exception):
    """Raised when existing story context cannot be loaded."""


def load_story_generation_context(
    db: Session,
    comic_id: UUID,
) -> StoryGenerationContext:
    """Load the latest saved story memory for a comic."""

    statement = select(StoryMemory).where(
        StoryMemory.comic_id == comic_id
    )

    memory = db.execute(statement).scalar_one_or_none()

    if memory is None:
        raise StoryContextError(
            f"No story memory found for comic '{comic_id}'. "
            "Process the comic before continuing its story."
        )

    key_facts = []

    for fact in memory.key_facts or []:
        if isinstance(fact, dict):
            key_facts.append(fact)
        else:
            key_facts.append({"fact": str(fact)})

    unresolved_threads = []

    for thread in memory.unresolved_threads or []:
        if isinstance(thread, str):
            unresolved_threads.append(thread)
        elif isinstance(thread, dict):
            description = (
                thread.get("description")
                or thread.get("title")
                or str(thread)
            )
            unresolved_threads.append(description)
        else:
            unresolved_threads.append(str(thread))

    current_state = memory.current_story_state or {}

    if not isinstance(current_state, dict):
        current_state = {}

    return StoryGenerationContext(
        comic_id=memory.comic_id,
        summary=memory.summary or "",
        key_facts=key_facts,
        unresolved_threads=unresolved_threads,
        current_story_state=current_state,
        last_analyzed_page=memory.last_analyzed_page,
    )