from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class GeneratedComicChapterCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    storyline_id: UUID
    chapter_plan_id: UUID | None = None
    chapter_number: int = Field(ge=1)

    pages: list[dict[str, Any]] = Field(default_factory=list)

    pdf_path: str | None = None

    total_pages: int = Field(ge=0)

    metadata: dict[str, Any] = Field(default_factory=dict)


class GeneratedComicChapterResponse(BaseModel):
    id: UUID
    storyline_id: UUID
    chapter_plan_id: UUID | None
    chapter_number: int
    status: str
    pages: list[dict[str, Any]]
    pdf_path: str | None
    total_pages: int
    metadata: dict[str, Any]

    model_config = ConfigDict(from_attributes=True)