
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.generated_story import GeneratedStoryline
from app.models.generated_comic import GeneratedComicChapter


class ComicChapterPersistenceError(Exception):
    """Raised when generated comic chapter persistence fails."""


def save_generated_comic_chapter(
    db: Session,
    *,
    storyline_id: UUID,
    chapter_number: int,
    chapter_plan_id: UUID | None = None,
    request: dict[str, Any],
    panels: list[dict[str, Any]],
    assembly_result: dict[str, Any],
    pdf_result: dict[str, Any],
    provider: str,
    model: str,
) -> GeneratedComicChapter:
    """Create or update a persisted generated comic chapter."""

    # Validate input.
    if chapter_number < 1:
        raise ComicChapterPersistenceError(
            "Chapter number must be at least 1."
        )

    if not isinstance(request, dict):
        raise ComicChapterPersistenceError(
            "Request must be a dictionary."
        )

    if not isinstance(panels, list) or not panels:
        raise ComicChapterPersistenceError(
            "Panels must be a non-empty list."
        )

    if not isinstance(assembly_result, dict):
        raise ComicChapterPersistenceError(
            "Invalid comic assembly result."
        )

    if not isinstance(pdf_result, dict):
        raise ComicChapterPersistenceError(
            "Invalid PDF export result."
        )

    if not isinstance(provider, str) or not provider.strip():
        raise ComicChapterPersistenceError(
            "Provider name is required."
        )

    if not isinstance(model, str) or not model.strip():
        raise ComicChapterPersistenceError(
            "Model name is required."
        )

    pages = assembly_result.get("pages")
    total_panels = assembly_result.get("total_panels")
    total_pages = assembly_result.get("total_pages")

    if not isinstance(pages, list) or not pages:
        raise ComicChapterPersistenceError(
            "Comic assembly must contain at least one page."
        )

    if not isinstance(total_panels, int) or total_panels < 1:
        raise ComicChapterPersistenceError(
            "Invalid total panel count."
        )

    if not isinstance(total_pages, int) or total_pages < 1:
        raise ComicChapterPersistenceError(
            "Invalid total page count."
        )

    if len(pages) != total_pages:
        raise ComicChapterPersistenceError(
            "Total pages does not match the assembled page data."
        )

    if len(panels) != total_panels:
        raise ComicChapterPersistenceError(
            "Total panels does not match the supplied panel data."
        )

    # Validate PDF file.
    raw_pdf_path = pdf_result.get("pdf_path")

    if not raw_pdf_path:
        raise ComicChapterPersistenceError(
            "PDF path is missing."
        )

    pdf_file = Path(raw_pdf_path).expanduser()

    if not pdf_file.is_file():
        raise ComicChapterPersistenceError(
            "PDF file does not exist."
        )

    resolved_pdf_path = str(pdf_file.resolve())

    # Validate storyline before writing.
    try:
        storyline = db.get(
            GeneratedStoryline,
            storyline_id,
        )

        if storyline is None:
            raise ComicChapterPersistenceError(
                "Storyline was not found."
            )

        # Find an existing chapter to support rerendering.
        statement = (
            select(GeneratedComicChapter)
            .where(
                GeneratedComicChapter.storyline_id == storyline_id,
                GeneratedComicChapter.chapter_number == chapter_number,
            )
        )

        record = db.scalar(statement)

        # Store the original request and PDF export details.
        request_data = {
            **request,
            "pdf": pdf_result,
        }

        if record is None:
            record = GeneratedComicChapter(
                storyline_id=storyline_id,
                chapter_plan_id=chapter_plan_id,
                chapter_number=chapter_number,
                total_panels=total_panels,
                total_pages=total_pages,
                panels_data=panels,
                pages_data=pages,
                request_data=request_data,
                pdf_path=resolved_pdf_path,
                provider=provider,
                model=model,
            )

            db.add(record)

        else:
            record.chapter_plan_id = chapter_plan_id
            record.total_panels = total_panels
            record.total_pages = total_pages
            record.panels_data = panels
            record.pages_data = pages
            record.request_data = request_data
            record.pdf_path = resolved_pdf_path
            record.provider = provider
            record.model = model

        db.flush()

        return record

    except ComicChapterPersistenceError:
        raise

    except SQLAlchemyError as exc:
        raise ComicChapterPersistenceError(
            "Database error while saving generated comic chapter."
        ) from exc


# Backward-compatible name used by the API endpoint.
def save_generated_chapter(
    db: Session,
    *,
    storyline_id: UUID,
    chapter_number: int,
    pages: list[dict[str, Any]],
    pdf_path: str | None = None,
    total_pages: int,
    metadata: dict[str, Any] | None = None,
    chapter_plan_id: UUID | None = None,
) -> GeneratedComicChapter:
    """Save a chapter using the API's pages-based interface."""

    if not isinstance(pages, list):
        raise ComicChapterPersistenceError(
            "Pages must be a list."
        )

    if total_pages < 0 or len(pages) != total_pages:
        raise ComicChapterPersistenceError(
            "Total pages does not match the supplied page data."
        )

    if not pdf_path or not Path(pdf_path).expanduser().is_file():
        raise ComicChapterPersistenceError(
            "PDF file does not exist."
        )

    metadata = metadata or {}

    panels = metadata.get("panels", [])

    if not isinstance(panels, list):
        raise ComicChapterPersistenceError(
            "Panel metadata must be a list."
        )

    return save_generated_comic_chapter(
        db,
        storyline_id=storyline_id,
        chapter_number=chapter_number,
        chapter_plan_id=chapter_plan_id,
        request=metadata,
        panels=panels,
        assembly_result={
            "total_panels": len(panels),
            "total_pages": total_pages,
            "pages": pages,
        },
        pdf_result={
            "pdf_path": pdf_path,
        },
        provider=str(metadata.get("provider", "unknown")),
        model=str(metadata.get("model", "unknown")),
    )


def get_generated_chapter(
    db: Session,
    chapter_id: UUID,
) -> GeneratedComicChapter | None:
    try:
        return db.get(
            GeneratedComicChapter,
            chapter_id,
        )

    except SQLAlchemyError as exc:
        raise ComicChapterPersistenceError(
            "Database error while retrieving generated chapter."
        ) from exc


def list_generated_chapters(
    db: Session,
    storyline_id: UUID,
) -> list[GeneratedComicChapter]:
    try:
        statement = (
            select(GeneratedComicChapter)
            .where(
                GeneratedComicChapter.storyline_id == storyline_id
            )
            .order_by(
                GeneratedComicChapter.chapter_number.asc()
            )
        )

        return list(db.scalars(statement).all())

    except SQLAlchemyError as exc:
        raise ComicChapterPersistenceError(
            "Database error while listing generated chapters."
        ) from exc


