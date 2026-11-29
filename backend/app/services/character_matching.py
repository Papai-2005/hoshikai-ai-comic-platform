from app.ai.schemas.character import (
    CharacterMatchResult,
    CharacterObservation,
)


def compare_character_observations(
    first: CharacterObservation,
    second: CharacterObservation,
) -> CharacterMatchResult:
    """Compare two observations using available descriptive evidence."""

    first_label = first.character_label.strip().casefold()
    second_label = second.character_label.strip().casefold()

    reasons = []

    if first_label and first_label == second_label:
        reasons.append("Character labels match.")

    first_features = {
        feature.strip().casefold()
        for feature in first.appearance.distinguishing_features
        if feature.strip()
    }

    second_features = {
        feature.strip().casefold()
        for feature in second.appearance.distinguishing_features
        if feature.strip()
    }

    common_features = first_features & second_features

    if common_features:
        reasons.append(
            "Shared distinguishing features: "
            + ", ".join(sorted(common_features))
        )

    is_match = bool(reasons)

    # Conservative heuristic confidence, not AI-calibrated probability.
    if first_label and first_label == second_label:
        confidence = 0.8
    elif common_features:
        confidence = 0.6
    else:
        confidence = 0.0

    return CharacterMatchResult(
        first_character_label=first.character_label,
        second_character_label=second.character_label,
        is_match=is_match,
        confidence=confidence,
        matching_reasons=reasons,
    )
