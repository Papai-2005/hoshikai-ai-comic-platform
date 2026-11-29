import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.schemas.character import CharacterProfile
from app.ai.schemas.story import StoryEvent, StoryTimelineResponse
from app.ai.schemas.continuity import StoryContinuityAnalysis
from app.models.story_memory import StoryMemory
from app.services.character_event_mapping import (
    map_story_events_to_characters,
)
from app.services.continuity_analysis import analyze_story_continuity
from app.services.timeline_management import build_story_timeline


class StoryMemoryIntegrationError(Exception):
    """Raised when story memory integration fails."""


def integrate_story_memory(
    db: Session,
    comic_id: uuid.UUID,
    events: list[StoryEvent],
    character_profiles: list[CharacterProfile] | None = None,
) -> dict:
    """
    Build and persist a complete story memory snapshot for a comic.

    The caller owns the database transaction and must commit or roll
    back the session.

    This function expects the complete set of extracted events for
    the comic, not just newly extracted events from one page.
    """
    if not isinstance(comic_id, uuid.UUID):
        raise StoryMemoryIntegrationError(
            "comic_id must be a UUID."
        )

    profiles = character_profiles or []

    try:
        # 1. Map event participants to known character profiles.
        mappings = map_story_events_to_characters(
            events,
            profiles,
        )

        # 2. Build the chronological timeline.
        timeline: StoryTimelineResponse = build_story_timeline(
            events
        )

        # 3. Analyze story continuity.
        continuity: StoryContinuityAnalysis = (
            analyze_story_continuity(
                events,
                mapping_results=mappings,
            )
        )

        # 4. Prepare story memory data.
        key_facts = [
            event.model_dump(mode="json")
            for event in events
        ]

        # Timeline entries contain the actual StoryEvent
        # inside their "event" attribute.
        summary = "\n".join(
            entry.event.description.strip()
            for entry in timeline.entries
            if entry.event.description.strip()
        )

        current_story_state = {
            "timeline": timeline.model_dump(mode="json"),
            "character_mappings": [
                mapping.model_dump(mode="json")
                for mapping in mappings
            ],
            "continuity_analysis": continuity.model_dump(
                mode="json"
            ),
        }

        # 5. Find existing memory or create a new one.
        statement = select(StoryMemory).where(
            StoryMemory.comic_id == comic_id
        )

        memory = db.scalar(statement)

        if memory is None:
            memory = StoryMemory(
                comic_id=comic_id,
                summary=summary,
                key_facts=key_facts,
                unresolved_threads=(
                    continuity.potential_unresolved_threads
                ),
                current_story_state=current_story_state,
                last_analyzed_page=timeline.last_page or 0,
            )
            db.add(memory)

        else:
            # Replace the snapshot instead of duplicating old events.
            memory.summary = summary
            memory.key_facts = key_facts
            memory.unresolved_threads = (
                continuity.potential_unresolved_threads
            )
            memory.current_story_state = current_story_state
            memory.last_analyzed_page = timeline.last_page or 0

        # Flush writes without committing the caller's transaction.
        db.flush()

        return {
            "memory": memory,
            "timeline": timeline,
            "character_mappings": mappings,
            "continuity_analysis": continuity,
        }

    except StoryMemoryIntegrationError:
        raise

    except Exception as error:
        raise StoryMemoryIntegrationError(
            f"Could not integrate and persist story memory: "
            f"{type(error).__name__}: {error}"
        ) from error

