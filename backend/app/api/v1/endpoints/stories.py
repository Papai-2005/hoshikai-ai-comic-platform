
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai.schemas.story_generation import (
    StoryGenerationRequest,
    StorylineDraft,
)
from app.ai.schemas.chapter import (
    ChapterPlanningRequest,
    ChapterPlanGeneration,
)
from app.core.database import get_db
from app.models.generated_story import GeneratedStoryline
from app.services.storyline_generation import generate_storyline
from app.services.chapter_planning import generate_chapter_plan
from app.services.story_persistence import (
    StoryPersistenceError,
    save_storyline,
    save_chapter_plan,
    get_saved_storyline,
    get_saved_chapter_plan,
)

from app.ai.schemas.comic_output import ComicChapterRenderRequest

from app.services.comic_chapter_pipeline import (
    render_comic_chapter,
    ComicChapterPipelineError,
)

router = APIRouter()


def get_story_provider():
    from app.ai.providers.factory import get_text_provider

    return get_text_provider()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_story(
    body: StoryGenerationRequest,
    db: Session = Depends(get_db),
    provider=Depends(get_story_provider),
):
    try:
        result = await generate_storyline(body, provider, db=db)

        record = save_storyline(
            db,
            request=body,
            storyline=result.storyline,
            provider=result.provider,
            model=result.model,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
        )

        db.commit()
        db.refresh(record)

        return {
            "id": str(record.id),
            "storyline": record.storyline_data,
            "provider": record.provider,
            "model": record.model,
        }

    except Exception:
        db.rollback()
        raise


@router.get("/{storyline_id}")
def retrieve_story(
    storyline_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    record = get_saved_storyline(db, storyline_id)

    if record is None:
        raise HTTPException(status_code=404, detail="Storyline not found.")

    plan = get_saved_chapter_plan(db, storyline_id)

    return {
        "id": str(record.id),
        "storyline": record.storyline_data,
        "chapter_plan": plan.chapter_plan_data if plan else None,
    }


@router.put("/{storyline_id}")
def update_story(
    storyline_id: uuid.UUID,
    storyline: StorylineDraft,
    db: Session = Depends(get_db),
):
    record = get_saved_storyline(db, storyline_id)

    if record is None:
        raise HTTPException(status_code=404, detail="Storyline not found.")

    record.storyline_data = storyline.model_dump(mode="json")
    db.commit()
    db.refresh(record)

    return {
        "id": str(record.id),
        "storyline": record.storyline_data,
    }


@router.post("/{storyline_id}/chapters")
async def generate_chapters(
    storyline_id: uuid.UUID,
    body: ChapterPlanningRequest,
    db: Session = Depends(get_db),
    provider=Depends(get_story_provider),
):
    record = get_saved_storyline(db, storyline_id)

    if record is None:
        raise HTTPException(status_code=404, detail="Storyline not found.")

    try:
        result = await generate_chapter_plan(body, provider)

        saved = save_chapter_plan(
            db,
            storyline_id=storyline_id,
            request=body,
            chapter_plan=result.chapter_plan,
            provider=result.provider,
            model=result.model,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
        )

        db.commit()
        db.refresh(saved)

        return {
            "storyline_id": str(storyline_id),
            "chapter_plan": saved.chapter_plan_data,
            "provider": saved.provider,
            "model": saved.model,
        }

    except StoryPersistenceError as error:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        db.rollback()
        raise


@router.post(
    "/{storyline_id}/chapters/{chapter_number}/render",
    status_code=status.HTTP_201_CREATED,
)
async def render_generated_chapter(
    storyline_id: uuid.UUID,
    chapter_number: int,
    body: ComicChapterRenderRequest,
    db: Session = Depends(get_db),
):
    if chapter_number < 1:
        raise HTTPException(
            status_code=400,
            detail="Chapter number must be at least 1.",
        )

    storyline = db.get(
        GeneratedStoryline,
        storyline_id,
    )

    if storyline is None:
        raise HTTPException(
            status_code=404,
            detail="Storyline not found.",
        )

    try:
        result = await render_comic_chapter(
            storyline_id=storyline_id,
            chapter_number=chapter_number,
            request=body,
            db=db,
        )

        # The API owns the transaction and commits only after
        # the entire rendering and persistence operation succeeds.
        db.commit()

        return result

    except ComicChapterPipelineError as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to render and save the comic chapter.",
        ) from exc

