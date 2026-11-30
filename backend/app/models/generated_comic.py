import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class GeneratedComicChapter(Base):
    __tablename__ = "generated_comic_chapters"

    __table_args__ = (
        UniqueConstraint(
            "storyline_id",
            "chapter_number",
            name="uq_generated_comic_chapter_storyline_number",
        ),
        CheckConstraint(
            "chapter_number >= 1",
            name="check_generated_comic_chapter_number",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    storyline_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey(
            "generated_storylines.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    chapter_plan_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey(
            "generated_chapter_plans.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    chapter_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="completed",
    )

    total_panels: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    total_pages: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    panels_data: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON,
        nullable=False,
    )

    pages_data: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON,
        nullable=False,
    )

    request_data: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
    )

    pdf_path: Mapped[str] = mapped_column(
        String(1000),
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    model: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
