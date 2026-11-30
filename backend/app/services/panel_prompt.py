
from app.ai.schemas.panel import ComicPanel
from app.ai.schemas.visual_reference import VisualConsistencyContext


def build_panel_prompt(
    panel: ComicPanel,
    visual_context: VisualConsistencyContext,
) -> str:
    """Build a detailed image-generation prompt for one comic panel."""

    sections = [
        f"Create a high-quality comic illustration.",
        f"Visual style: {visual_context.visual_style}",
        f"Scene: {panel.scene_description}",
        f"Background: {panel.background}",
        f"Camera shot: {panel.shot_type.value}",
        f"Panel layout: {panel.layout.value}",
    ]

    if panel.camera_angle:
        sections.append(f"Camera angle: {panel.camera_angle}")

    if panel.lighting:
        sections.append(f"Lighting: {panel.lighting}")

    if panel.visual_style:
        sections.append(f"Panel-specific style: {panel.visual_style}")

    if panel.characters:
        sections.append("CHARACTERS:")

        for character in panel.characters:
            details = [
                f"Name: {character.character_name}",
                f"Action: {character.action}",
            ]

            if character.emotion:
                details.append(f"Emotion: {character.emotion}")

            if character.visual_reference:
                details.append(
                    f"Appearance reference: {character.visual_reference}"
                )

            sections.append(" | ".join(details))

    if visual_context.references:
        sections.append("CHARACTER VISUAL CONSISTENCY:")

        for reference in visual_context.references:
            details = [
                f"Name: {reference.character_name}",
                f"Appearance: {reference.appearance_description}",
            ]

            if reference.hair_description:
                details.append(f"Hair: {reference.hair_description}")

            if reference.eye_description:
                details.append(f"Eyes: {reference.eye_description}")

            if reference.clothing_description:
                details.append(
                    f"Clothing: {reference.clothing_description}"
                )

            if reference.distinguishing_features:
                details.append(
                    "Features: "
                    + ", ".join(reference.distinguishing_features)
                )

            sections.append(" | ".join(details))

    sections.append(
        "IMPORTANT: Preserve character identity, proportions, clothing, "
        "and distinguishing features. Follow the supplied visual style."
    )

    sections.append(
        "Do not generate text, dialogue, captions, or speech bubbles "
        "inside the illustration. These will be rendered separately."
    )

    return "\n\n".join(sections)
