import uuid

from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterObservation,
    CharacterProfile,
)


def _merge_unique(first: list[str], second: list[str]) -> list[str]:
    """Combine two lists while preserving order and removing duplicates."""

    return list(dict.fromkeys(first + second))


def _merge_appearance(
    first: CharacterAppearance,
    second: CharacterAppearance,
) -> CharacterAppearance:
    """Keep known appearance details and add newly observed features."""

    return CharacterAppearance(
        apparent_age=first.apparent_age or second.apparent_age,
        hair=first.hair or second.hair,
        eyes=first.eyes or second.eyes,
        skin_tone=first.skin_tone or second.skin_tone,
        body_type=first.body_type or second.body_type,
        distinguishing_features=_merge_unique(
            first.distinguishing_features,
            second.distinguishing_features,
        ),
    )


def _merge_clothing(
    first: CharacterClothing,
    second: CharacterClothing,
) -> CharacterClothing:
    """Combine clothing and accessory observations."""

    return CharacterClothing(
        outfit_description=(
            first.outfit_description or second.outfit_description
        ),
        accessories=_merge_unique(
            first.accessories,
            second.accessories,
        ),
    )


def build_character_profiles(
    observations: list[CharacterObservation],
) -> list[CharacterProfile]:
    """Build consolidated profiles using stable character labels."""

    grouped: dict[str, CharacterProfile] = {}

    for observation in sorted(
        observations,
        key=lambda item: item.page_number,
    ):
        label = observation.character_label.strip()

        if not label:
            continue

        profile = grouped.get(label)

        if profile is None:
            grouped[label] = CharacterProfile(
    character_id=str(uuid.uuid4()),
    character_label=label,
    name=None,
    aliases=[],
    appearance=observation.appearance,
    clothing=observation.clothing,
    personality_indicators=[],
    personality_evidence=[],
    first_appearance_page=observation.page_number,
    observed_pages=[observation.page_number],
    additional_notes=[
        observation.visual_description
    ] if observation.visual_description else [],
)
            continue

        profile.appearance = _merge_appearance(
            profile.appearance,
            observation.appearance,
        )

        profile.clothing = _merge_clothing(
            profile.clothing,
            observation.clothing,
        )

        if observation.page_number not in profile.observed_pages:
            profile.observed_pages.append(
                observation.page_number
            )

        if (
            observation.visual_description
            and observation.visual_description
            not in profile.additional_notes
        ):
            profile.additional_notes.append(
                observation.visual_description
            )

    return sorted(
        grouped.values(),
        key=lambda profile: profile.first_appearance_page,
    )
