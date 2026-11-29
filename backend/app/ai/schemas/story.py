from pydantic import BaseModel, Field


class StoryEvent(BaseModel):
    """An important event identified in a comic."""

    event_id: str

    page_number: int = Field(gt=0)

    event_type: str = Field(min_length=1)

    description: str = Field(min_length=1)

    participants: list[str] = Field(
        default_factory=list
    )

    location: str | None = None

    significance: str = ""

    evidence: list[str] = Field(
        default_factory=list
    )


class StoryEventExtractionRequest(BaseModel):
    """Input for extracting story events from a comic page."""

    page_number: int = Field(gt=0)

    scene_description: str = ""

    extracted_text: str = ""

    characters_detected: list[str] = Field(
        default_factory=list
    )

    actions_detected: list[str] = Field(
        default_factory=list
    )

    additional_observations: list[str] = Field(
        default_factory=list
    )


class StoryEventExtractionResponse(BaseModel):
    """Structured events extracted from a comic page."""

    page_number: int = Field(gt=0)

    events: list[StoryEvent] = Field(
        default_factory=list
    )


class StoryEventCharacterMapping(BaseModel):
    """A successfully resolved event participant."""

    participant_name: str

    character_id: str

    character_label: str

    matched_by: str


class AmbiguousCharacterMatch(BaseModel):
    """A participant matching multiple character profiles."""

    participant_name: str

    candidate_character_ids: list[str] = Field(
        default_factory=list
    )

    candidate_character_labels: list[str] = Field(
        default_factory=list
    )


class CharacterEventMappingResult(BaseModel):
    """Character mappings associated with one story event."""

    event_id: str

    page_number: int = Field(gt=0)

    mappings: list[StoryEventCharacterMapping] = Field(
        default_factory=list
    )

    unmatched_participants: list[str] = Field(
        default_factory=list
    )

    ambiguous_participants: list[AmbiguousCharacterMatch] = Field(
        default_factory=list
    )


class StoryTimelineEntry(BaseModel):
    """An event's position in the overall story timeline."""

    sequence_number: int = Field(gt=0)

    page_event_order: int = Field(gt=0)

    event: StoryEvent


class StoryTimelineResponse(BaseModel):
    """Chronologically organized events from a comic."""

    total_events: int = Field(ge=0)

    first_page: int | None = None

    last_page: int | None = None

    entries: list[StoryTimelineEntry] = Field(
        default_factory=list
    )

