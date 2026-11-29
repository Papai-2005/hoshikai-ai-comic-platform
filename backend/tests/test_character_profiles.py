from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterObservation,
)
from app.services.character_profiles import build_character_profiles


def make_observation(
    label: str,
    page: int,
    hair: str | None = None,
    accessory: str | None = None,
):
    return CharacterObservation(
        character_label=label,
        page_number=page,
        visual_description=f"{label} appears on page {page}.",
        appearance=CharacterAppearance(
            hair=hair,
        ),
        clothing=CharacterClothing(
            accessories=[accessory] if accessory else [],
        ),
    )


def test_profiles_merge_observations_for_same_label():
    observations = [
        make_observation("Hero", 2, hair="Black"),
        make_observation("Hero", 5, accessory="Glasses"),
    ]

    profiles = build_character_profiles(observations)

    assert len(profiles) == 1

    hero = profiles[0]

    assert hero.first_appearance_page == 2
    assert hero.observed_pages == [2, 5]
    assert hero.appearance.hair == "Black"
    assert hero.clothing.accessories == ["Glasses"]


def test_profiles_keep_different_labels_separate():
    observations = [
        make_observation("Hero", 1),
        make_observation("Villain", 2),
    ]

    profiles = build_character_profiles(observations)

    assert len(profiles) == 2
    assert profiles[0].first_appearance_page == 1
    assert profiles[1].first_appearance_page == 2


def test_profiles_remove_duplicate_observations():
    observations = [
        make_observation("Hero", 2, hair="Black"),
        make_observation("Hero", 2, hair="Black"),
    ]

    profiles = build_character_profiles(observations)

    assert len(profiles) == 1
    assert profiles[0].observed_pages == [2]
    assert len(profiles[0].additional_notes) == 1


def test_empty_observations_return_empty_profiles():
    assert build_character_profiles([]) == []
