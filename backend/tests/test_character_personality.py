from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterObservation,
)
from app.services.character_personality import (
    analyze_character_personality,
)


def make_observation(label, page, actions=None, dialogue=None):
    return CharacterObservation(
        character_label=label,
        page_number=page,
        visual_description="Character observed.",
        appearance=CharacterAppearance(),
        clothing=CharacterClothing(),
        actions=actions or [],
        dialogue=dialogue or [],
    )


def test_personality_indicators_from_actions():
    observations = [
        make_observation(
            "Hero",
            2,
            actions=["protecting"],
        )
    ]

    results = analyze_character_personality(observations)

    assert len(results) == 1
    assert "brave" in results[0].indicators
    assert results[0].evidence[0].page_number == 2


def test_personality_indicators_from_dialogue():
    observations = [
        make_observation(
            "Hero",
            3,
            dialogue=["I will protect my friends."],
        )
    ]

    results = analyze_character_personality(observations)

    assert "brave" in results[0].indicators
    assert results[0].evidence[0].evidence_type == "dialogue"


def test_multiple_observations_are_grouped():
    observations = [
        make_observation("Hero", 1, actions=["helping"]),
        make_observation("Hero", 4, actions=["training"]),
    ]

    results = analyze_character_personality(observations)

    assert len(results) == 1
    assert "kind" in results[0].indicators
    assert "determined" in results[0].indicators
    assert len(results[0].evidence) == 2


def test_no_evidence_means_no_personality_claims():
    observations = [
        make_observation(
            "Hero",
            1,
            actions=["walking"],
            dialogue=["Hello there."],
        )
    ]

    results = analyze_character_personality(observations)

    assert len(results) == 1
    assert results[0].indicators == []
    assert results[0].evidence == []


def test_empty_observations():
    assert analyze_character_personality([]) == []
