
import pytest

from app.ai.schemas.visual_reference import CharacterVisualReference
from app.services.visual_reference import (
    VisualReferenceError,
    build_visual_consistency_context,
    delete_visual_reference,
    get_visual_reference,
    list_visual_references,
    save_visual_reference,
)


def make_reference():
    return CharacterVisualReference(
        character_id="character-001",
        character_name="Arin",
        appearance_description="A young warrior with a distinctive appearance.",
        hair_description="Short black hair",
        eye_description="Blue eyes",
        clothing_description="Dark blue jacket",
        distinguishing_features=["Scar over left eyebrow"],
        art_style="Japanese manga",
    )


def test_save_and_retrieve_visual_reference(tmp_path):
    reference = make_reference()

    save_visual_reference(reference, tmp_path)
    retrieved = get_visual_reference("character-001", tmp_path)

    assert retrieved is not None
    assert retrieved.character_name == "Arin"
    assert retrieved.hair_description == "Short black hair"


def test_list_visual_references(tmp_path):
    save_visual_reference(make_reference(), tmp_path)

    references = list_visual_references(tmp_path)

    assert len(references) == 1
    assert references[0].character_id == "character-001"


def test_delete_visual_reference(tmp_path):
    save_visual_reference(make_reference(), tmp_path)

    assert delete_visual_reference("character-001", tmp_path)
    assert get_visual_reference("character-001", tmp_path) is None
    assert not delete_visual_reference("character-001", tmp_path)


def test_missing_reference_returns_none(tmp_path):
    assert get_visual_reference("missing-character", tmp_path) is None


def test_missing_reference_image_is_rejected(tmp_path):
    reference = make_reference().model_copy(
        update={"reference_image_path": str(tmp_path / "missing.png")}
    )

    with pytest.raises(VisualReferenceError):
        save_visual_reference(reference, tmp_path)


def test_build_visual_consistency_context():
    reference = make_reference()

    context = build_visual_consistency_context(
        references=[reference],
        visual_style="Japanese manga",
    )

    assert context.visual_style == "Japanese manga"
    assert len(context.references) == 1
    assert "consistent character identity" in (
        context.consistency_instructions
    )
