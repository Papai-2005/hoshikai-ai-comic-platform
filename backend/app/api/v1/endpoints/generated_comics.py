import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.ai.schemas.comic_persistence import (
    GeneratedComicChapterCreate,
)
from app.services.comic_chapter_persistence import (
    ComicChapterPersistenceError,
    save_generated_chapter,
    get_generated_chapter,
    list_generated_chapters,
)

router = APIRouter()


def _chapter_response(record):
    return {
        "id": str(record.id),
        "storyline_id": str(record.storyline_id),
        "chapter_plan_id": (
            str(record.chapter_plan_id)
            if record.chapter_plan_id
            else None
        ),
        "chapter_number": record.chapter_number,
        "status": record.status,
        "pages": record.pages_data,
        "pdf_path": record.pdf_path,
        "total_pages": record.total_pages,
        "metadata": {
            key: value
            for key, value in record.request_data.items()
            if key != "pdf"
        },
        "created_at": record.created_at,
        "updated_at": record.updated_at,
    }


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def persist_generated_chapter(
    body: GeneratedComicChapterCreate,
    db: Session = Depends(get_db),
):
    try:
        record = save_generated_chapter(
            db,
            storyline_id=body.storyline_id,
            chapter_plan_id=body.chapter_plan_id,
            chapter_number=body.chapter_number,
            pages=body.pages,
            pdf_path=body.pdf_path,
            total_pages=body.total_pages,
            metadata=body.metadata,
        )

        db.commit()
        db.refresh(record)

        return _chapter_response(record)

    except ComicChapterPersistenceError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception:
        db.rollback()
        raise


@router.get("/storyline/{storyline_id}")
def retrieve_storyline_chapters(
    storyline_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    records = list_generated_chapters(db, storyline_id)

    return {
        "storyline_id": str(storyline_id),
        "total_chapters": len(records),
        "chapters": [
            _chapter_response(record)
            for record in records
        ],
    }


@router.get("/{chapter_id}")
def retrieve_generated_chapter(
    chapter_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    record = get_generated_chapter(db, chapter_id)

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Generated chapter not found.",
        )

    return _chapter_response(record)