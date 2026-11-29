
import re

from app.ai.schemas.continuity import (
    ContinuityIssue,
    StoryContinuityAnalysis,
)
from app.ai.schemas.story import (
    CharacterEventMappingResult,
    StoryEvent,
)


UNRESOLVED_MARKERS = (
    "unresolved",
    "mystery",
    "secret",
    "promise",
    "missing",
    "unfinished",
    "to be continued",
    "unknown",
)


# These patterns deliberately detect only explicit English alive/dead
# statements. They do not attempt broad semantic interpretation.
STATUS_PATTERNS = (
    re.compile(
        r"\b(?P<name>[A-Z][A-Za-z0-9_'’-]*(?:\s+[A-Z][A-Za-z0-9_'’-]*){0,2})"
        r"\s+is\s+(?P<status>alive|dead)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?P<name>[A-Z][A-Za-z0-9_'’-]*(?:\s+[A-Z][A-Za-z0-9_'’-]*){0,2})"
        r"\s+(?P<status>died|survived)\b",
        re.IGNORECASE,
    ),
)


def _extract_status_facts(
    event: StoryEvent,
) -> list[tuple[str, str, str]]:
    """Extract narrowly defined alive/dead statements from event text."""

    text = f"{event.description} {event.significance}"
    facts = []

    for pattern in STATUS_PATTERNS:
        for match in pattern.finditer(text):
            name = " ".join(match.group("name").casefold().split())
            status = match.group("status").casefold()

            if status in {"alive", "survived"}:
                normalized_status = "alive"
            else:
                normalized_status = "dead"

            facts.append(
                (name, normalized_status, match.group(0))
            )

    return facts


def _find_status_contradictions(
    events: list[StoryEvent],
) -> list[ContinuityIssue]:
    """Find explicit alive/dead statements that conflict across events."""

    known_facts: dict[str, tuple[str, StoryEvent, str]] = {}
    issues = []

    for event in events:
        for name, status, evidence in _extract_status_facts(event):
            previous = known_facts.get(name)

            if previous is None:
                known_facts[name] = (status, event, evidence)
                continue

            previous_status, previous_event, previous_evidence = previous

            if previous_status != status:
                issues.append(
                    ContinuityIssue(
                        issue_type="possible_character_status_contradiction",
                        severity="warning",
                        description=(
                            f"Conflicting alive/dead statements were "
                            f"found for '{name}'."
                        ),
                        event_ids=[
                            previous_event.event_id,
                            event.event_id,
                        ],
                        page_numbers=[
                            previous_event.page_number,
                            event.page_number,
                        ],
                        evidence=[
                            previous_evidence,
                            evidence,
                        ],
                        suggested_action=(
                            "Review both events and confirm whether "
                            "the character's status changed for a "
                            "valid story reason."
                        ),
                    )
                )
            else:
                known_facts[name] = (status, event, evidence)

    return issues


def analyze_story_continuity(
    events: list[StoryEvent],
    mapping_results: list[CharacterEventMappingResult] | None = None,
) -> StoryContinuityAnalysis:
    """
    Analyze story events for potential continuity problems.

    Checks:
    - Duplicate event IDs.
    - Events supplied in decreasing page order.
    - Explicit alive/dead statement contradictions.
    - Potential unresolved story threads.
    - Unmatched and ambiguous character mappings.

    This is a rule-based review, not a complete semantic understanding
    of the story.
    """

    issues: list[ContinuityIssue] = []
    unresolved_threads: list[str] = []

    # Check duplicate event IDs.
    event_positions: dict[str, StoryEvent] = {}

    for event in events:
        previous = event_positions.get(event.event_id)

        if previous is not None:
            issues.append(
                ContinuityIssue(
                    issue_type="duplicate_event_id",
                    severity="error",
                    description=(
                        f"Duplicate event ID '{event.event_id}' "
                        "was found."
                    ),
                    event_ids=[event.event_id],
                    page_numbers=[
                        previous.page_number,
                        event.page_number,
                    ],
                    evidence=[
                        f"First occurrence: page {previous.page_number}.",
                        f"Repeated occurrence: page {event.page_number}.",
                    ],
                    suggested_action=(
                        "Assign unique IDs to distinct story events."
                    ),
                )
            )
        else:
            event_positions[event.event_id] = event

    # Check whether the supplied event sequence moves backwards
    # through comic pages.
    for previous, current in zip(events, events[1:]):
        if current.page_number < previous.page_number:
            issues.append(
                ContinuityIssue(
                    issue_type="event_page_order",
                    severity="warning",
                    description=(
                        "Events were supplied in decreasing page order."
                    ),
                    event_ids=[
                        previous.event_id,
                        current.event_id,
                    ],
                    page_numbers=[
                        previous.page_number,
                        current.page_number,
                    ],
                    evidence=[
                        f"{previous.event_id} appears on page "
                        f"{previous.page_number}.",
                        f"{current.event_id} appears on page "
                        f"{current.page_number}.",
                    ],
                    suggested_action=(
                        "Review the event sequence or sort events "
                        "using the story timeline."
                    ),
                )
            )

    # Detect narrowly defined, explicit character status conflicts.
    issues.extend(_find_status_contradictions(events))

    # Identify possible unresolved threads using explicit markers.
    for event in events:
        searchable_text = (
            f"{event.description} {event.significance}"
        ).casefold()

        matching_markers = [
            marker
            for marker in UNRESOLVED_MARKERS
            if marker in searchable_text
        ]

        if matching_markers:
            thread = (
                f"Page {event.page_number}: {event.description}"
            )

            unresolved_threads.append(thread)

            issues.append(
                ContinuityIssue(
                    issue_type="potential_unresolved_thread",
                    severity="info",
                    description=(
                        "This event contains language that may "
                        "indicate an unresolved story thread."
                    ),
                    event_ids=[event.event_id],
                    page_numbers=[event.page_number],
                    evidence=[
                        f"Detected markers: {', '.join(matching_markers)}",
                        event.description,
                    ],
                    suggested_action=(
                        "Review whether this plot point is resolved "
                        "in a later event."
                    ),
                )
            )

    # Include character mapping warnings when mapping results exist.
    for mapping in mapping_results or []:

        for participant in mapping.unmatched_participants:
            issues.append(
                ContinuityIssue(
                    issue_type="unmatched_character",
                    severity="warning",
                    description=(
                        f"Participant '{participant}' could not be "
                        "matched to a known character profile."
                    ),
                    event_ids=[mapping.event_id],
                    page_numbers=[mapping.page_number],
                    evidence=[participant],
                    suggested_action=(
                        "Check the participant's name, aliases, "
                        "and existing character profiles."
                    ),
                )
            )

        for ambiguous in mapping.ambiguous_participants:
            issues.append(
                ContinuityIssue(
                    issue_type="ambiguous_character",
                    severity="warning",
                    description=(
                        f"Participant '{ambiguous.participant_name}' "
                        "matches multiple character profiles."
                    ),
                    event_ids=[mapping.event_id],
                    page_numbers=[mapping.page_number],
                    evidence=ambiguous.candidate_character_labels,
                    suggested_action=(
                        "Review the candidate profiles and resolve "
                        "the character identity manually."
                    ),
                )
            )

    return StoryContinuityAnalysis(
        total_events=len(events),
        issues=issues,
        potential_unresolved_threads=unresolved_threads,
    )
