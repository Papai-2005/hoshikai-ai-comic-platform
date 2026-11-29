import uuid

from sqlalchemy.orm import Session

from app.ai.schemas.character import (
    CharacterObservation,
    CharacterProfile,
)
from app.services.character_personality import (
    analyze_character_personality,
)
from app.services.character_persistence import (
    save_character_profiles,
)
from app.services.character_profiles import (
    build_character_profiles,
)


class CharacterPipelineError(Exception):
    """Raised when the character analysis pipeline fails."""


def process_character_observations(
    db: Session,
    comic_id: uuid.UUID | str,
    observations: list[CharacterObservation],
) -> list[CharacterProfile]:
    """
    Build character profiles, attach personality evidence,
    and persist the results for a comic.
    """

    try:
        # Step 1: Consolidate observations into character profiles.
        profiles = build_character_profiles(observations)

        # Step 2: Analyze personality using available evidence.
        personality_results = analyze_character_personality(
            observations
        )

        # Step 3: Attach personality results to matching profiles.
        personality_lookup = {
            result.character_label.casefold(): result
            for result in personality_results
        }

        for profile in profiles:
            personality = personality_lookup.get(
                profile.character_label.casefold()
            )

            if personality is None:
                continue

            profile.personality_indicators = (
                personality.indicators
            )

            profile.personality_evidence = [
                evidence.model_dump(mode="json")
                for evidence in personality.evidence
            ]

        # Step 4: Save the completed profiles in PostgreSQL.
        saved_profiles = save_character_profiles(
            db=db,
            comic_id=comic_id,
            profiles=profiles,
        )

        return saved_profiles

    except Exception as error:
        raise CharacterPipelineError(
            "Unable to complete character analysis pipeline."
        ) from error
