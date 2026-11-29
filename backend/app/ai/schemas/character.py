from pydantic import BaseModel, Field


class CharacterAppearance(BaseModel):
    """Physical appearance of a comic character."""

    apparent_age: str | None = None
    hair: str | None = None
    eyes: str | None = None
    skin_tone: str | None = None
    body_type: str | None = None
    distinguishing_features: list[str] = Field(
        default_factory=list
    )


class CharacterClothing(BaseModel):
    """Clothing and accessories observed in a comic."""

    outfit_description: str = ""
    accessories: list[str] = Field(default_factory=list)


class CharacterObservation(BaseModel):
    """A character's appearance on an individual comic page."""

    character_label: str = Field(min_length=1)
    page_number: int = Field(gt=0)

    visual_description: str
    appearance: CharacterAppearance
    clothing: CharacterClothing

    expressions: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    dialogue: list[str] = Field(default_factory=list)


class CharacterProfile(BaseModel):
    """Consolidated character information across comic pages."""

    character_id: str
    character_label: str = Field(min_length=1)
    name: str | None = None

    aliases: list[str] = Field(default_factory=list)

    appearance: CharacterAppearance
    clothing: CharacterClothing

    personality_indicators: list[str] = Field(
        default_factory=list
    )

    personality_evidence: list[dict] = Field(
        default_factory=list
    )

    first_appearance_page: int = Field(gt=0)
    observed_pages: list[int] = Field(default_factory=list)

    additional_notes: list[str] = Field(
        default_factory=list
    )


class CharacterExtractionRequest(BaseModel):
    """Input required to extract character observations from a page."""

    page_number: int = Field(gt=0)
    scene_description: str = ""
    extracted_text: str = ""
    characters_detected: list[str] = Field(default_factory=list)
    actions_detected: list[str] = Field(default_factory=list)
    expressions_detected: list[str] = Field(default_factory=list)


class CharacterExtractionResponse(BaseModel):
    """Structured character observations extracted from a page."""

    page_number: int = Field(gt=0)
    observations: list[CharacterObservation] = Field(
        default_factory=list
    )


class CharacterMatchResult(BaseModel):
    """Result of comparing two character observations."""

    first_character_label: str
    second_character_label: str

    is_match: bool
    confidence: float = Field(ge=0.0, le=1.0)

    matching_reasons: list[str] = Field(
        default_factory=list
    )


class CharacterPersonalityEvidence(BaseModel):
    """Evidence supporting a possible personality indicator."""

    indicator: str = Field(min_length=1)
    evidence_type: str = Field(min_length=1)
    evidence_text: str = Field(min_length=1)
    page_number: int = Field(gt=0)


class CharacterPersonalityAnalysis(BaseModel):
    """Personality indicators supported by comic evidence."""

    character_label: str = Field(min_length=1)

    indicators: list[str] = Field(
        default_factory=list
    )

    evidence: list[CharacterPersonalityEvidence] = Field(
        default_factory=list
    )

