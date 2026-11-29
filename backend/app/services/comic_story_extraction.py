from app.ai.schemas.comic_extraction import (
    ComicStoryExtractionResult,
)
from app.ai.schemas.story import (
    DialogueLine,
    PlotDevelopment,
    StoryEvent,
    StoryEventExtractionRequest,
    StoryLocation,
)
from app.ai.story_base import StoryEventExtractionProvider
from app.services.story_extraction import (
    extract_page_story_events,
)


class ComicStoryExtractionError(Exception):
    """Raised when complete comic story extraction fails."""


def _validate_unique_ids(
    items: list,
    id_attribute: str,
    entity_name: str,
) -> None:
    """Reject duplicate IDs instead of silently losing extracted data."""

    seen: set[str] = set()

    for item in items:
        item_id = getattr(item, id_attribute)

        if item_id in seen:
            raise ComicStoryExtractionError(
                f"Duplicate {entity_name} ID detected: {item_id}"
            )

        seen.add(item_id)


def _merge_locations(
    locations: list[StoryLocation],
) -> list[StoryLocation]:
    """
    Merge repeated references to the same location.

    The first extracted location name and description are preserved.
    Evidence is combined, and the earliest appearance page is retained.
    """

    merged: dict[str, StoryLocation] = {}

    for location in locations:
        existing = merged.get(location.location_id)

        if existing is None:
            merged[location.location_id] = location
            continue

        evidence = list(existing.evidence)

        for item in location.evidence:
            if item not in evidence:
                evidence.append(item)

        merged[location.location_id] = StoryLocation(
            location_id=existing.location_id,
            name=existing.name,
            description=existing.description,
            first_appearance_page=min(
                existing.first_appearance_page,
                location.first_appearance_page,
            ),
            evidence=evidence,
        )

    return list(merged.values())


async def extract_comic_story(
    page_requests: list[StoryEventExtractionRequest],
    provider: StoryEventExtractionProvider,
) -> ComicStoryExtractionResult:
    """
    Extract and aggregate story information from every comic page.

    Pages are processed sequentially in ascending page order.
    A failure on any page aborts the complete extraction.
    """

    if not page_requests:
        return ComicStoryExtractionResult(
            total_pages=0,
            processed_pages=[],
        )

    page_numbers = [
        request.page_number for request in page_requests
    ]

    if len(page_numbers) != len(set(page_numbers)):
        raise ComicStoryExtractionError(
            "Duplicate page numbers were supplied."
        )

    ordered_requests = sorted(
        page_requests,
        key=lambda request: request.page_number,
    )

    events: list[StoryEvent] = []
    dialogues: list[DialogueLine] = []
    locations: list[StoryLocation] = []
    plot_developments: list[PlotDevelopment] = []
    processed_pages: list[int] = []

    try:
        for request in ordered_requests:
            response = await extract_page_story_events(
                request,
                provider,
            )

            if response.page_number != request.page_number:
                raise ComicStoryExtractionError(
                    "Extraction response page number does not "
                    f"match request page {request.page_number}."
                )

            events.extend(response.events)
            dialogues.extend(response.dialogues)
            locations.extend(response.locations)
            plot_developments.extend(
                response.plot_developments
            )

            processed_pages.append(request.page_number)

        # Never silently discard duplicate extracted entities.
        _validate_unique_ids(
            events,
            "event_id",
            "event",
        )
        _validate_unique_ids(
            dialogues,
            "dialogue_id",
            "dialogue",
        )
        _validate_unique_ids(
            plot_developments,
            "plot_development_id",
            "plot development",
        )

        merged_locations = _merge_locations(locations)

        # Keep the final result in chronological order.
        events.sort(
            key=lambda item: (
                item.page_number,
                item.panel_order or 0,
            )
        )

        dialogues.sort(
            key=lambda item: (
                item.page_number,
                item.panel_order or 0,
            )
        )

        plot_developments.sort(
            key=lambda item: item.page_number
        )

        merged_locations.sort(
            key=lambda item: (
                item.first_appearance_page,
                item.location_id,
            )
        )

        return ComicStoryExtractionResult(
            total_pages=len(ordered_requests),
            processed_pages=processed_pages,
            events=events,
            dialogues=dialogues,
            locations=merged_locations,
            plot_developments=plot_developments,
        )

    except ComicStoryExtractionError:
        raise

    except Exception as error:
        raise ComicStoryExtractionError(
            "Comic story extraction failed: "
            f"{type(error).__name__}: {error}"
        ) from error