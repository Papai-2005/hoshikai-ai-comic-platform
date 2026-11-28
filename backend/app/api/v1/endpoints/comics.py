from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from fastapi.responses import FileResponse

from app.models.comic_page import ComicPage
from app.schemas.comic import ComicPagesResponse

from app.core.database import get_db
from app.models.comic import Comic
from app.schemas.comic import ComicUploadResponse
from app.services.comic_upload import (
    ComicUploadError,
    save_comic_upload,
)

from uuid import UUID

from app.schemas.comic import ComicProcessingResponse
from app.services.comic_processing import (
    ComicProcessingError,
    process_comic,
)


router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[5]
UPLOAD_DIRECTORY = PROJECT_ROOT / "uploads" / "originals"


@router.post(
    "/",
    response_model=ComicUploadResponse,
    status_code=201,
    tags=["Comics"],
)
async def upload_comic(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    saved_file = None

    try:
        file_data = await save_comic_upload(
            upload_file=file,
            upload_root=UPLOAD_DIRECTORY,
        )

        saved_file = Path(file_data["storage_path"])

        comic = Comic(
            **file_data,
            processing_status="uploaded",
        )

        db.add(comic)
        db.commit()
        db.refresh(comic)

        return comic

    except ComicUploadError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        db.rollback()

        if saved_file is not None:
            saved_file.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Unable to save the comic upload.",
        ) from error

    finally:
        await file.close()

@router.post(
    "/{comic_id}/process",
    response_model=ComicProcessingResponse,
    tags=["Comics"],
)
def process_uploaded_comic(
    comic_id: UUID,
    db: Session = Depends(get_db),
):
    comic = db.get(Comic, comic_id)

    if comic is None:
        raise HTTPException(
            status_code=404,
            detail="Comic not found.",
        )

    try:
        return process_comic(
            db=db,
            comic=comic,
        )

    except ComicProcessingError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

@router.get(
    "/{comic_id}/pages",
    response_model=ComicPagesResponse,
    tags=["Comics"],
)
def get_comic_pages(
    comic_id: UUID,
    db: Session = Depends(get_db),
):
    comic = db.get(Comic, comic_id)

    if comic is None:
        raise HTTPException(
            status_code=404,
            detail="Comic not found.",
        )

    if comic.processing_status != "completed":
        raise HTTPException(
            status_code=409,
            detail="Comic processing is not completed.",
        )

    pages = (
        db.query(ComicPage)
        .filter(ComicPage.comic_id == comic_id)
        .order_by(ComicPage.page_number.asc())
        .all()
    )

    return {
        "comic_id": comic_id,
        "total_pages": len(pages),
        "pages": pages,
    }

@router.get(
    "/{comic_id}/pages/{page_number}/image",
    tags=["Comics"],
)
def get_comic_page_image(
    comic_id: UUID,
    page_number: int,
    db: Session = Depends(get_db),
):
    if page_number < 1:
        raise HTTPException(
            status_code=400,
            detail="Page number must be at least 1.",
        )

    page = (
        db.query(ComicPage)
        .filter(
            ComicPage.comic_id == comic_id,
            ComicPage.page_number == page_number,
        )
        .first()
    )

    if page is None:
        raise HTTPException(
            status_code=404,
            detail="Comic page not found.",
        )

    processed_root = (
        PROJECT_ROOT / "uploads" / "processed"
    ).resolve()

    image_path = (
        PROJECT_ROOT / page.image_path
    ).resolve()

    # Prevent access to files outside processed uploads.
    try:
        image_path.relative_to(processed_root)
    except ValueError as error:
        raise HTTPException(
            status_code=403,
            detail="Invalid image location.",
        ) from error

    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Comic page image not found.",
        )

    return FileResponse(
        path=str(image_path),
        media_type="image/png",
    )