
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from app.ai.schemas.panel import ComicPanel
from app.ai.schemas.visual_reference import (
    CharacterVisualReference,
)


class ComicChapterRenderRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    approved: Literal[True]

    chapter_title: str = Field(
        min_length=1,
        max_length=200,
    )

    visual_style: str = Field(
        min_length=2,
        max_length=200,
    )

    panels: list[ComicPanel] = Field(
        min_length=1,
        max_length=100,
    )

    visual_references: list[
        CharacterVisualReference
    ] = Field(default_factory=list)

    page_width: int = Field(
        default=1654,
        ge=600,
        le=3000,
    )

    page_height: int = Field(
        default=2339,
        ge=800,
        le=4000,
    )

    columns: int = Field(
        default=2,
        ge=1,
        le=4,
    )

    panels_per_page: int = Field(
        default=4,
        ge=1,
        le=20,
    )

    margin: int = Field(
        default=80,
        ge=0,
        le=300,
    )

    gutter: int = Field(
        default=24,
        ge=0,
        le=150,
    )

    pdf_dpi: int = Field(
        default=150,
        ge=72,
        le=600,
    )

    @field_validator("chapter_title", "visual_style")
    @classmethod
    def validate_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Field cannot be empty.")

        return value

    @field_validator("panels")
    @classmethod
    def validate_panel_numbers(cls, panels):

        numbers = [
            panel.panel_number
            for panel in panels
        ]

        expected = list(
            range(1, len(panels) + 1)
        )

        if numbers != expected:
            raise ValueError(
                "Panel numbers must start at 1 "
                "and be sequential."
            )

        return panels
