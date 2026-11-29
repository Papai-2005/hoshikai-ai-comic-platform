from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.ai.schemas.story_generation import StoryContentMode

from app.ai.schemas.story_generation import (
    StoryContentMode,
    StorylineDraft,
)


class ChapterCharacterDevelopment(BaseModel):
    """A character's development within a particular chapter."""

    model_config = ConfigDict(extra="forbid")

    character_name: str = Field(min_length=1, max_length=150)
    starting_state: str = Field(min_length=1, max_length=1500)
    development: str = Field(min_length=1, max_length=2000)
    ending_state: str = Field(min_length=1, max_length=1500)


class ChapterPlan(BaseModel):
    """Structured plan for one comic chapter."""

    model_config = ConfigDict(extra="forbid")

    chapter_number: int = Field(ge=1, le=50)
    title: str = Field(min_length=1, max_length=200)
    summary: str = Field(min_length=20, max_length=4000)

    opening: str = Field(min_length=10, max_length=3000)
    middle: str = Field(min_length=10, max_length=4000)
    ending: str = Field(min_length=10, max_length=3000)

    character_appearances: list[str] = Field(
        default_factory=list,
        max_length=30,
    )

    character_developments: list[ChapterCharacterDevelopment] = Field(
        default_factory=list,
        max_length=30,
    )

    key_events: list[str] = Field(
        min_length=1,
        max_length=30,
    )

    unresolved_threads: list[str] = Field(
        default_factory=list,
        max_length=30,
    )

    cliffhanger: str | None = Field(
        default=None,
        max_length=2000,
    )

    continuity_from_previous: list[str] = Field(
        default_factory=list,
        max_length=20,
    )

    continuity_to_next: list[str] = Field(
        default_factory=list,
        max_length=20,
    )

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Chapter title cannot be empty.")

        return value

    @field_validator("character_appearances", "key_events",
                     "unresolved_threads", "continuity_from_previous",
                     "continuity_to_next")
    @classmethod
    def normalize_text_lists(cls, values: list[str]) -> list[str]:
        cleaned = []

        for value in values:
            value = value.strip()

            if not value:
                raise ValueError(
                    "List entries cannot be empty."
                )

            if value not in cleaned:
                cleaned.append(value)

        return cleaned

    @field_validator("cliffhanger")
    @classmethod
    def normalize_cliffhanger(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()
        return value or None


class ChapterPlanningRequest(BaseModel):
    """Input used to create a chapter-by-chapter plan."""

    model_config = ConfigDict(extra="forbid")

    storyline: "StorylineDraft"
    chapter_count: int = Field(ge=1, le=50)
    language: str = Field(
        default="English",
        min_length=2,
        max_length=60,
    )
    additional_instructions: str | None = Field(
        default=None,
        max_length=5000,
    )

    @field_validator("language")
    @classmethod
    def normalize_language(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Language cannot be empty.")

        return value

    @field_validator("additional_instructions")
    @classmethod
    def normalize_instructions(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()
        return value or None


class ChapterPlanGeneration(BaseModel):
    """Chapter plan content returned by the AI."""

    model_config = ConfigDict(extra="forbid")

    storyline_title: str = Field(min_length=1, max_length=200)
    content_mode: StoryContentMode
    total_chapters: int = Field(ge=1, le=50)
    chapters: list[ChapterPlan] = Field(min_length=1, max_length=50)
    overall_continuity_notes: list[str] = Field(
        default_factory=list,
        max_length=30,
    )


class ChapterPlanResponse(ChapterPlanGeneration):
    """Complete chapter plan with generation metadata."""

    provider: str = Field(min_length=1, max_length=50)
    model: str = Field(min_length=1, max_length=150)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)