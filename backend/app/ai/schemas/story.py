from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------
# STORY EVENTS
# ---------------------------------------------------------

class StoryEvent(BaseModel):
    """An important event identified in a comic."""

    event_id: str 

    page_number: int = Field(gt=0)

    panel_order: int | None = Field(default=None, gt=0)

    event_type: str = Field(min_length=1)

    description: str = Field(min_length=1)

    participants: list[str] = Field(default_factory=list)

    location: str | None = None

    location_id: str | None = None

    significance: str = ""

    evidence: list[str] = Field(default_factory=list)

    dialogue_ids: list[str] = Field(default_factory=list)

    plot_development_ids: list[str] = Field(default_factory=list)


# ---------------------------------------------------------
# DIALOGUE
# ---------------------------------------------------------

class DialogueLine(BaseModel):
    """A dialogue, thought, narration, or sound effect."""

    dialogue_id: str = Field(min_length=1)

    page_number: int = Field(gt=0)

    panel_order: int | None = Field(default=None, gt=0)

    speaker: str | None = None

    speaker_character_id: str | None = None

    text: str = Field(min_length=1)

    dialogue_type: Literal[
        "spoken",
        "thought",
        "narration",
        "sound_effect",
        "caption",
        "unknown",
    ] = "spoken"

    evidence: list[str] = Field(default_factory=list)


# ---------------------------------------------------------
# LOCATIONS
# ---------------------------------------------------------

class StoryLocation(BaseModel):
    """A location appearing in the comic's story."""

    location_id: str = Field(min_length=1)

    name: str = Field(min_length=1)

    description: str = ""

    first_appearance_page: int = Field(gt=0)

    evidence: list[str] = Field(default_factory=list)


# ---------------------------------------------------------
# PLOT DEVELOPMENTS
# ---------------------------------------------------------

class PlotDevelopment(BaseModel):
    """A meaningful development in the overall storyline."""

    plot_development_id: str = Field(min_length=1)

    page_number: int = Field(gt=0)

    development_type: Literal[
        "conflict",
        "revelation",
        "turning_point",
        "foreshadowing",
        "resolution",
        "cliffhanger",
        "relationship_change",
        "other",
    ]

    description: str = Field(min_length=1)

    involved_characters: list[str] = Field(default_factory=list)

    related_event_ids: list[str] = Field(default_factory=list)

    status: Literal[
        "ongoing",
        "resolved",
        "uncertain",
    ] = "uncertain"

    evidence: list[str] = Field(default_factory=list)


# ---------------------------------------------------------
# STORY EXTRACTION REQUEST
# ---------------------------------------------------------

class StoryEventExtractionRequest(BaseModel):
    """Input for extracting story information from a comic page."""

    page_number: int = Field(gt=0)

    scene_description: str = ""

    extracted_text: str = ""

    characters_detected: list[str] = Field(default_factory=list)

    actions_detected: list[str] = Field(default_factory=list)

    additional_observations: list[str] = Field(default_factory=list)

    panel_descriptions: list[str] = Field(default_factory=list)

    dialogue_candidates: list[str] = Field(default_factory=list)

    location_candidates: list[str] = Field(default_factory=list)

    plot_observations: list[str] = Field(default_factory=list)


# ---------------------------------------------------------
# STORY EXTRACTION RESPONSE
# ---------------------------------------------------------

class StoryEventExtractionResponse(BaseModel):
    """Structured story information extracted from one comic page."""

    page_number: int = Field(gt=0)

    events: list[StoryEvent] = Field(default_factory=list)

    dialogues: list[DialogueLine] = Field(default_factory=list)

    locations: list[StoryLocation] = Field(default_factory=list)

    plot_developments: list[PlotDevelopment] = Field(
        default_factory=list
    )


# ---------------------------------------------------------
# CHARACTER-EVENT MAPPING
# ---------------------------------------------------------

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


# ---------------------------------------------------------
# STORY TIMELINE
# ---------------------------------------------------------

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


