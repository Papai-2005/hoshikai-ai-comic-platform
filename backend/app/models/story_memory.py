import uuid

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class StoryMemory(Base):
    __tablename__ = "comic_story_memories"

    __table_args__ = (
        UniqueConstraint(
            "comic_id",
            name="uq_comic_story_memory",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    comic_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("comics.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    summary: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="",
    )

    key_facts: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    unresolved_threads: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    current_story_state: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    last_analyzed_page: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )