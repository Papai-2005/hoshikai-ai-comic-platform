
from app.ai.schemas.story import (
    StoryEvent,
    StoryTimelineEntry,
    StoryTimelineResponse,
)


class TimelineManagementError(Exception):
    """Raised when story timeline construction fails."""


def build_story_timeline(
    events: list[StoryEvent],
) -> StoryTimelineResponse:
    """
    Organize story events using comic page order.

    Events from the same page retain their original input order.
    Every event receives a unique sequential timeline position.
    """

    seen_event_ids = set()

    for event in events:

        if not event.event_id.strip():
            raise TimelineManagementError(
                "Story events must have a non-empty event ID."
            )

        if event.event_id in seen_event_ids:
            raise TimelineManagementError(
                f"Duplicate story event ID: {event.event_id}"
            )

        seen_event_ids.add(event.event_id)

    # Python sorting is stable, so events on the same page
    # retain their original extraction order.
    sorted_events = sorted(
        events,
        key=lambda event: event.page_number,
    )

    entries = []
    page_event_counts = {}

    for sequence_number, event in enumerate(
        sorted_events,
        start=1,
    ):

        page_event_counts[event.page_number] = (
            page_event_counts.get(event.page_number, 0) + 1
        )

        entries.append(
            StoryTimelineEntry(
                sequence_number=sequence_number,
                page_event_order=page_event_counts[
                    event.page_number
                ],
                event=event,
            )
        )

    if not sorted_events:
        return StoryTimelineResponse(
            total_events=0,
            first_page=None,
            last_page=None,
            entries=[],
        )

    return StoryTimelineResponse(
        total_events=len(entries),
        first_page=sorted_events[0].page_number,
        last_page=sorted_events[-1].page_number,
        entries=entries,
    )
