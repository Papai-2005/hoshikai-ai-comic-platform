import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.schemas.comic_extraction import (
    ComicStoryExtractionResult,
)
from app.ai.schemas.story import StoryEventExtractionRequest
from app.ai.story_base import StoryEventExtractionProvider
from app.models.comic import Comic
from app.models.comic_page import ComicPage
from app.models.story_memory import StoryMemory
from app.services.comic_story_extraction import (
    extract_comic_story,
)
from app.services.story_memory_integration import (
    integrate_story_memory,
)


class ComicStoryPersistenceError(Exception):
    """Raised when comic story extraction or persistence fails."""


def _build_page_request(
    page: ComicPage,
) -> StoryEventExtractionRequest:
    """Convert a stored comic page into an extraction request."""

    return StoryEventExtractionRequest(
        page_number=page.page_number,
        scene_description="",
        extracted_text=page.extracted_text or "",
        characters_detected=[],
        actions_detected=[],
        additional_observations=[],
        panel_descriptions=[],
        dialogue_candidates=[],
        location_candidates=[],
        plot_observations=[],
    )


async def extract_and_persist_comic_story(
    db: Session,
    comic_id: uuid.UUID,
    provider: StoryEventExtractionProvider,
) -> dict:
    """
    Extract story data for a fully processed comic and persist it.

    The caller owns the transaction. This service flushes changes
    but deliberately does not commit.
    """

    if not isinstance(comic_id, uuid.UUID):
        raise ComicStoryPersistenceError(
            "comic_id must be a UUID."
        )

    try:
        # 1. Find the comic.
        comic = db.scalar(
            select(Comic).where(Comic.id == comic_id)
        )

        if comic is None:
            raise ComicStoryPersistenceError(
                "Comic was not found."
            )

        if comic.processing_status != "completed":
            raise ComicStoryPersistenceError(
                "Comic must finish file processing before "
                "story extraction can begin."
            )

        # 2. Load all pages in chronological order.
        pages = list(
            db.scalars(
                select(ComicPage)
                .where(ComicPage.comic_id == comic_id)
                .order_by(ComicPage.page_number.asc())
            ).all()
        )

        if not pages:
            raise ComicStoryPersistenceError(
                "No processed pages were found for this comic."
            )

        if comic.page_count is not None and len(pages) != comic.page_count:
            raise ComicStoryPersistenceError(
                "Stored page count does not match the comic's "
                f"declared page count ({len(pages)} found, "
                f"{comic.page_count} expected)."
            )

        # 3. Convert pages into extraction requests.
        page_requests = [
            _build_page_request(page)
            for page in pages
        ]

        # 4. Extract and aggregate the complete comic.
        extraction: ComicStoryExtractionResult = (
            await extract_comic_story(
                page_requests=page_requests,
                provider=provider,
            )
        )

        # 5. Build or update the existing story-memory record.
        memory_result = integrate_story_memory(
            db=db,
            comic_id=comic_id,
            events=extraction.events,
        )

        memory: StoryMemory = memory_result["memory"]

        # 6. Preserve the existing timeline, mappings and continuity
        # analysis, and add the newly extracted structured data.
        current_state = dict(memory.current_story_state or {})

        current_state.update(
            {
                "extraction_version": "1.0",
                "total_pages": extraction.total_pages,
                "processed_pages": extraction.processed_pages,
                "dialogues": [
                    item.model_dump(mode="json")
                    for item in extraction.dialogues
                ],
                "locations": [
                    item.model_dump(mode="json")
                    for item in extraction.locations
                ],
                "plot_developments": [
                    item.model_dump(mode="json")
                    for item in extraction.plot_developments
                ],
                "extraction_summary": {
                    "total_events": len(extraction.events),
                    "total_dialogues": len(extraction.dialogues),
                    "total_locations": len(extraction.locations),
                    "total_plot_developments": len(
                        extraction.plot_developments
                    ),
                },
            }
        )

        # Reassign the JSON object so SQLAlchemy detects the change.
        memory.current_story_state = current_state

        db.flush()

        return {
            "comic_id": comic_id,
            "memory": memory,
            "extraction": extraction,
            "timeline": memory_result["timeline"],
            "character_mappings": memory_result[
                "character_mappings"
            ],
            "continuity_analysis": memory_result[
                "continuity_analysis"
            ],
        }

    except ComicStoryPersistenceError:
        raise

    except Exception as error:
        raise ComicStoryPersistenceError(
            "Could not extract and persist comic story: "
            f"{type(error).__name__}: {error}"
        ) from error