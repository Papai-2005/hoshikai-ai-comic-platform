
from pathlib import Path
from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.providers.mock_image import MockImageGenerationProvider
from app.ai.schemas.comic_output import ComicChapterRenderRequest

from app.services.visual_reference import (
    build_visual_consistency_context,
)

from app.services.panel_generation import generate_panel_image

from app.services.dialogue_renderer import (
    render_dialogue_on_panel,
)

from app.services.comic_page_assembler import (
    assemble_comic_pages,
    export_comic_pdf,
)

from app.services.comic_chapter_persistence import (
    save_generated_chapter,
    ComicChapterPersistenceError,
)


BACKEND_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_ROOT = (
    BACKEND_ROOT
    / "storage"
    / "comic_output"
)


class ComicChapterPipelineError(Exception):
    """Raised when comic chapter rendering or persistence fails."""


async def render_comic_chapter(
    storyline_id,
    chapter_number: int,
    request: ComicChapterRenderRequest,
    *,
    db: Session,
):
    # Step 0: Validate identifiers.
    try:
        storyline_uuid = UUID(str(storyline_id))
    except (ValueError, TypeError, AttributeError) as exc:
        raise ComicChapterPipelineError(
            "Invalid storyline ID."
        ) from exc

    if chapter_number < 1:
        raise ComicChapterPipelineError(
            "Chapter number must be at least 1."
        )

    if not request.panels:
        raise ComicChapterPipelineError(
            "Cannot render a chapter without panels."
        )

    # Step 1: Prepare output directories.
    chapter_dir = (
        OUTPUT_ROOT
        / str(storyline_uuid)
        / f"chapter_{chapter_number:02d}"
    )

    generated_dir = chapter_dir / "generated_panels"
    rendered_dir = chapter_dir / "rendered_panels"
    pages_dir = chapter_dir / "pages"
    exports_dir = chapter_dir / "exports"

    try:
        for directory in (
            generated_dir,
            rendered_dir,
            pages_dir,
            exports_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)

    except OSError as exc:
        raise ComicChapterPipelineError(
            "Unable to create chapter output directories."
        ) from exc

    # Step 2: Initialize local image provider.
    # This provider creates placeholders, not AI artwork.
    provider = MockImageGenerationProvider(
        output_dir=generated_dir
    )

    # Step 3: Build visual consistency context.
    try:
        visual_context = build_visual_consistency_context(
            references=request.visual_references,
            visual_style=request.visual_style,
        )

    except Exception as exc:
        raise ComicChapterPipelineError(
            "Failed to build visual consistency context."
        ) from exc

    panel_results = []

    # Step 4: Generate panels and render dialogue.
    for panel in request.panels:
        try:
            generated = await generate_panel_image(
                panel=panel,
                visual_context=visual_context,
                provider=provider,
                output_dir=generated_dir,
            )

            rendered_path = (
                rendered_dir
                / f"panel_{panel.panel_number:03d}.png"
            )

            render_dialogue_on_panel(
                image_path=generated["image_path"],
                dialogue=panel.dialogue,
                output_path=str(rendered_path),
            )

            if not rendered_path.is_file():
                raise FileNotFoundError(
                    "Dialogue-rendered panel was not created."
                )

            panel_results.append({
                "panel_number": panel.panel_number,
                "scene_description": panel.scene_description,
                "generated_image_path": generated["image_path"],
                "rendered_image_path": str(
                    rendered_path.resolve()
                ),
                "provider": generated["provider"],
                "model": generated["model"],
                "prompt": generated["prompt"],
                "dialogue": [
                    item.model_dump(mode="json")
                    for item in panel.dialogue
                ],
                "sound_effects": panel.sound_effects,
            })

        except Exception as exc:
            raise ComicChapterPipelineError(
                f"Panel {panel.panel_number} generation or "
                "dialogue rendering failed."
            ) from exc

    # Step 5: Assemble comic pages.
    try:
        assembly = assemble_comic_pages(
            panel_images=[
                {
                    "panel_number": item["panel_number"],
                    "image_path": item["rendered_image_path"],
                }
                for item in panel_results
            ],
            output_dir=pages_dir,
            chapter_number=chapter_number,
            page_width=request.page_width,
            page_height=request.page_height,
            columns=request.columns,
            panels_per_page=request.panels_per_page,
            margin=request.margin,
            gutter=request.gutter,
        )

    except Exception as exc:
        raise ComicChapterPipelineError(
            "Failed to assemble comic pages."
        ) from exc

    if not assembly.get("pages"):
        raise ComicChapterPipelineError(
            "Comic page assembly produced no pages."
        )

    # Step 6: Export chapter PDF.
    pdf_path = (
        exports_dir
        / f"chapter_{chapter_number:02d}.pdf"
    )

    try:
        pdf_result = export_comic_pdf(
            page_images=assembly["pages"],
            output_path=str(pdf_path),
            dpi=request.pdf_dpi,
        )

    except Exception as exc:
        raise ComicChapterPipelineError(
            "Failed to export chapter PDF."
        ) from exc

    # Step 7: Persist the successfully rendered chapter.
    try:
        saved_chapter = save_generated_chapter(
            db,
            storyline_id=storyline_uuid,
            chapter_number=chapter_number,
            pages=assembly["pages"],
            pdf_path=pdf_result["pdf_path"],
            total_pages=assembly["total_pages"],
            metadata={
                "panels": panel_results,
                "provider": provider.provider_name,
                "model": "local-placeholder",
                "pdf": pdf_result,
            },
        )

    except ComicChapterPersistenceError as exc:
        raise ComicChapterPipelineError(
            "Comic was rendered, but database persistence failed."
        ) from exc

    except Exception as exc:
        raise ComicChapterPipelineError(
            "Unexpected error while persisting generated chapter."
        ) from exc

    # Step 8: Return completed chapter information.
    return {
        "id": str(saved_chapter.id),
        "storyline_id": str(saved_chapter.storyline_id),
        "chapter_number": chapter_number,
        "provider": provider.provider_name,
        "model": "local-placeholder",
        "total_panels": assembly["total_panels"],
        "total_pages": assembly["total_pages"],
        "panels": panel_results,
        "pages": assembly["pages"],
        "pdf": pdf_result,
        "persistence_status": "saved",
    }


