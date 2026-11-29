from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterObservation,
)
from app.services.character_matching import (
    compare_character_observations,
)


def make_observation(label, page, features=None):
    return CharacterObservation(
        character_label=label,
        page_number=page,
        visual_description="Character observation.",
        appearance=CharacterAppearance(
            distinguishing_features=features or [],
        ),
        clothing=CharacterClothing(),
    )


def test_matching_labels_are_recognized():
    first = make_observation("Hero", 1)
    second = make_observation("Hero", 5)

    result = compare_character_observations(first, second)

    assert result.is_match is True
    assert result.confidence == 0.8


def test_shared_features_are_recognized():
    first = make_observation(
        "Unknown A", 1, ["Star-shaped scar"]
    )
    second = make_observation(
        "Unknown B", 4, ["Star-shaped scar"]
    )

    result = compare_character_observations(first, second)

    assert result.is_match is True
    assert result.confidence == 0.6


def test_unrelated_observations_are_not_matched():
    first = make_observation("Hero", 1, ["Scar"])
    second = make_observation("Villain", 4, ["Glasses"])

    result = compare_character_observations(first, second)

    assert result.is_match is False
    assert result.confidence == 0.0
