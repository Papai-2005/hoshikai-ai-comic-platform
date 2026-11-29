import uuid

from sqlalchemy import (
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


class Character(Base):
    __tablename__ = "comic_characters"

    __table_args__ = (
        UniqueConstraint(
            "comic_id",
            "character_label",
            name="uq_comic_character_label",
        ),
    )

    # Unique character identifier
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Associated comic
    comic_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("comics.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Character information
    character_label: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    aliases: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    # Structured character profile
    appearance: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    clothing: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    personality_indicators: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    personality_evidence: Mapped[list] = mapped_column(
    JSON,
    nullable=False,
    default=list,
)

    personality_evidence: Mapped[list] = mapped_column(
    JSON,
    nullable=False,
    default=list,
)

    # Appearance and continuity information
    first_appearance_page: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    observed_pages: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    additional_notes: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    # Timestamps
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
