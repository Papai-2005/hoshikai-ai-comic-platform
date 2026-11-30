
import hashlib
import json
from pathlib import Path

from app.ai.schemas.visual_reference import (
    CharacterVisualReference,
    VisualConsistencyContext,
)


class VisualReferenceError(Exception):
    """Raised when visual-reference operations fail."""


def _reference_file(storage_dir: str | Path, character_id: str) -> Path:
    if not character_id or not character_id.strip():
        raise VisualReferenceError("Character ID cannot be empty.")

    safe_id = hashlib.sha256(character_id.encode("utf-8")).hexdigest()
    return Path(storage_dir) / f"{safe_id}.json"


def save_visual_reference(
    reference: CharacterVisualReference,
    storage_dir: str | Path,
) -> CharacterVisualReference:
    directory = Path(storage_dir)
    directory.mkdir(parents=True, exist_ok=True)

    if reference.reference_image_path:
        image_path = Path(reference.reference_image_path)
        if not image_path.is_file():
            raise VisualReferenceError(
                f"Reference image does not exist: {image_path}"
            )

    destination = _reference_file(directory, reference.character_id)
    temporary = destination.with_suffix(".tmp")

    try:
        temporary.write_text(
            reference.model_dump_json(indent=2),
            encoding="utf-8",
        )
        temporary.replace(destination)
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise VisualReferenceError(
            f"Could not save visual reference: {exc}"
        ) from exc

    return reference


def get_visual_reference(
    character_id: str,
    storage_dir: str | Path,
) -> CharacterVisualReference | None:
    source = _reference_file(storage_dir, character_id)

    if not source.is_file():
        return None

    try:
        data = source.read_text(encoding="utf-8")
        return CharacterVisualReference.model_validate_json(data)
    except (OSError, ValueError) as exc:
        raise VisualReferenceError(
            f"Could not load visual reference: {exc}"
        ) from exc


def list_visual_references(
    storage_dir: str | Path,
) -> list[CharacterVisualReference]:
    directory = Path(storage_dir)

    if not directory.exists():
        return []

    references = []

    for source in sorted(directory.glob("*.json")):
        try:
            data = source.read_text(encoding="utf-8")
            references.append(
                CharacterVisualReference.model_validate_json(data)
            )
        except (OSError, ValueError) as exc:
            raise VisualReferenceError(
                f"Invalid visual-reference file {source.name}: {exc}"
            ) from exc

    return references


def delete_visual_reference(
    character_id: str,
    storage_dir: str | Path,
) -> bool:
    source = _reference_file(storage_dir, character_id)

    if not source.exists():
        return False

    try:
        source.unlink()
        return True
    except OSError as exc:
        raise VisualReferenceError(
            f"Could not delete visual reference: {exc}"
        ) from exc


def build_visual_consistency_context(
    references: list[CharacterVisualReference],
    visual_style: str,
) -> VisualConsistencyContext:
    if not visual_style or not visual_style.strip():
        raise VisualReferenceError("Visual style cannot be empty.")

    instructions = [
        "Maintain consistent character identity across every panel.",
        "Preserve each character's hair, eyes, clothing, and distinguishing features.",
        "Do not arbitrarily change character age, appearance, or proportions.",
        f"Use the following visual style consistently: {visual_style}.",
    ]

    return VisualConsistencyContext(
        visual_style=visual_style,
        references=references,
        consistency_instructions=" ".join(instructions),
    )
