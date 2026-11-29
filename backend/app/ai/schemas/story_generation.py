from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class StoryCreationMode(str, Enum):
    ORIGINAL = "original"
    CONTINUATION = "continuation"


class StoryContentMode(str, Enum):
    GENERAL = "general"
    ADULT_18_PLUS = "adult_18_plus"


class StoryGenerationRequest(BaseModel):
    """User-provided settings for generating a new storyline."""

    model_config = ConfigDict(extra="forbid")

    story_idea: str = Field(
        min_length=10,
        max_length=10000,
    )

    creation_mode: StoryCreationMode = (
        StoryCreationMode.ORIGINAL
    )

    comic_id: UUID | None = None

    chapter_count: int = Field(
        default=1,
        ge=1,
        le=50,
    )

    genres: list[str] = Field(
        default_factory=list,
        max_length=8,
    )

    tone: str = Field(
        default="Balanced",
        min_length=2,
        max_length=120,
    )

    language: str = Field(
        default="English",
        min_length=2,
        max_length=60,
    )

    content_mode: StoryContentMode = (
        StoryContentMode.GENERAL
    )

    additional_instructions: str | None = Field(
        default=None,
        max_length=5000,
    )

    @field_validator("story_idea", "tone", "language")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value

    @field_validator("additional_instructions")
    @classmethod
    def strip_optional_instructions(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()
        return value or None

    @field_validator("genres")
    @classmethod
    def validate_genres(
        cls,
        genres: list[str],
    ) -> list[str]:
        cleaned = []

        for genre in genres:
            genre = genre.strip()

            if not genre:
                raise ValueError(
                    "Genre names cannot be empty."
                )

            if genre not in cleaned:
                cleaned.append(genre)

        return cleaned

    @model_validator(mode="after")
    def validate_creation_mode(self):
        if (
            self.creation_mode
            == StoryCreationMode.CONTINUATION
            and self.comic_id is None
        ):
            raise ValueError(
                "comic_id is required when continuing "
                "an existing comic."
            )

        return self


class StoryGenerationContext(BaseModel):
    """Existing story information supplied internally to the AI."""

    model_config = ConfigDict(extra="forbid")

    comic_id: UUID

    summary: str = ""

    key_facts: list[dict[str, Any]] = Field(
        default_factory=list
    )

    unresolved_threads: list[str] = Field(
        default_factory=list
    )

    current_story_state: dict[str, Any] = Field(
        default_factory=dict
    )

    last_analyzed_page: int = Field(
        default=0,
        ge=0,
    )


class CharacterArc(BaseModel):
    """Planned development of one character."""

    model_config = ConfigDict(extra="forbid")

    character_name: str = Field(
        min_length=1,
        max_length=150,
    )

    starting_state: str = Field(
        min_length=1,
        max_length=2000,
    )

    intended_development: str = Field(
        min_length=1,
        max_length=3000,
    )

    ending_state: str = Field(
        min_length=1,
        max_length=2000,
    )


class StorylineDraft(BaseModel):
    """Structured storyline produced by the AI."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        min_length=1,
        max_length=200,
    )

    logline: str = Field(
        min_length=10,
        max_length=1000,
    )

    synopsis: str = Field(
        min_length=30,
        max_length=10000,
    )

    central_conflict: str = Field(
        min_length=10,
        max_length=3000,
    )

    themes: list[str] = Field(
        min_length=1,
        max_length=8,
    )

    character_arcs: list[CharacterArc] = Field(
        default_factory=list,
        max_length=30,
    )

    unresolved_threads_to_address: list[str] = Field(
        default_factory=list,
        max_length=30,
    )

    planned_ending: str = Field(
        min_length=10,
        max_length=3000,
    )

    continuity_notes: list[str] = Field(
        default_factory=list,
        max_length=30,
    )

    content_mode: StoryContentMode


class StorylineGenerationResponse(BaseModel):
    """Validated result and basic generation metadata."""

    model_config = ConfigDict(extra="forbid")

    storyline: StorylineDraft

    provider: str = Field(
        min_length=1,
        max_length=50,
    )

    model: str = Field(
        min_length=1,
        max_length=150,
    )

    input_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    output_tokens: int | None = Field(
        default=None,
        ge=0,
    )