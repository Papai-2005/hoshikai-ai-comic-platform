from pydantic import BaseModel, Field

from app.ai.schemas.story import (
    DialogueLine,
    PlotDevelopment,
    StoryEvent,
    StoryLocation,
)


class ComicStoryExtractionResult(BaseModel):
    """Aggregated extraction results for a complete comic."""

    total_pages: int = Field(ge=0)
    processed_pages: list[int] = Field(default_factory=list)

    events: list[StoryEvent] = Field(default_factory=list)
    dialogues: list[DialogueLine] = Field(default_factory=list)
    locations: list[StoryLocation] = Field(default_factory=list)
    plot_developments: list[PlotDevelopment] = Field(
        default_factory=list
    )