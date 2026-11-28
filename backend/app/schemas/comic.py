from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ComicUploadResponse(BaseModel):
    id: UUID
    title: str
    original_filename: str
    stored_filename: str
    file_type: str
    mime_type: str
    file_size_bytes: int
    processing_status: str
    created_at: datetime

class ComicProcessingResponse(BaseModel):
    comic_id: UUID
    status: str
    page_count: int
    processed_pages: int

    model_config = ConfigDict(from_attributes=True)

class ComicPageResponse(BaseModel):
    id: UUID
    comic_id: UUID
    page_number: int
    extracted_text: str
    image_path: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ComicPagesResponse(BaseModel):
    comic_id: UUID
    total_pages: int
    pages: list[ComicPageResponse]
