from collections import defaultdict

from app.ai.schemas.character import CharacterProfile
from app.ai.schemas.story import (
    AmbiguousCharacterMatch,
    CharacterEventMappingResult,
    StoryEvent,
    StoryEventCharacterMapping,
)


def normalize_participant(value: str) -> str:
    """Normalize names and aliases for reliable comparison."""

    return " ".join(value.casefold().split())


def map_story_events_to_characters(
    events: list[StoryEvent],
    character_profiles: list[CharacterProfile],
) -> list[CharacterEventMappingResult]:
    """
    Map story event participants to existing character profiles.

    Matching priority:
    1. Character label
    2. Character name
    3. Character alias

    Ambiguous matches are reported instead of guessed.
    """

    label_index = defaultdict(list)
    name_index = defaultdict(list)
    alias_index = defaultdict(list)

    # Build lookup indexes from existing character profiles.
    for profile in character_profiles:

        label = normalize_participant(
            profile.character_label
        )

        if label:
            label_index[label].append(profile)

        if profile.name:
            name = normalize_participant(profile.name)

            if name:
                name_index[name].append(profile)

        for alias in profile.aliases:
            normalized_alias = normalize_participant(alias)

            if normalized_alias:
                alias_index[normalized_alias].append(profile)

    results = []

    for event in events:

        mappings = []
        unmatched = []
        ambiguous = []

        processed_participants = set()

        for participant in event.participants:

            normalized = normalize_participant(participant)

            if not normalized:
                continue

            # Avoid duplicate processing within one event.
            if normalized in processed_participants:
                continue

            processed_participants.add(normalized)

            # Apply matching priority.
            candidates = label_index.get(normalized, [])
            matched_by = "character_label"

            if not candidates:
                candidates = name_index.get(normalized, [])
                matched_by = "name"

            if not candidates:
                candidates = alias_index.get(normalized, [])
                matched_by = "alias"

            # Deduplicate profiles by their character ID.
            unique_candidates = {
                profile.character_id: profile
                for profile in candidates
            }

            candidates = list(unique_candidates.values())

            if not candidates:
                unmatched.append(participant)
                continue

            if len(candidates) > 1:

                ambiguous.append(
                    AmbiguousCharacterMatch(
                        participant_name=participant,
                        candidate_character_ids=[
                            profile.character_id
                            for profile in candidates
                        ],
                        candidate_character_labels=[
                            profile.character_label
                            for profile in candidates
                        ],
                    )
                )

                continue

            matched_profile = candidates[0]

            mappings.append(
                StoryEventCharacterMapping(
                    participant_name=participant,
                    character_id=matched_profile.character_id,
                    character_label=matched_profile.character_label,
                    matched_by=matched_by,
                )
            )

        results.append(
            CharacterEventMappingResult(
                event_id=event.event_id,
                page_number=event.page_number,
                mappings=mappings,
                unmatched_participants=unmatched,
                ambiguous_participants=ambiguous,
            )
        )

    return results
