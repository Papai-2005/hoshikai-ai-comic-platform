
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class PanelShotType(str, Enum):
    EXTREME_CLOSE_UP = "extreme_close_up"
    CLOSE_UP = "close_up"
    MEDIUM_SHOT = "medium_shot"
    WIDE_SHOT = "wide_shot"
    EXTREME_WIDE_SHOT = "extreme_wide_shot"
    OVER_THE_SHOULDER = "over_the_shoulder"


class PanelLayout(str, Enum):
    SQUARE = "square"
    PORTRAIT = "portrait"
    LANDSCAPE = "landscape"
    CINEMATIC = "cinematic"


class DialogueType(str, Enum):
    SPEECH = "speech"
    THOUGHT = "thought"
    NARRATION = "narration"
    WHISPER = "whisper"
    SHOUT = "shout"


class PanelCharacter(BaseModel):
    model_config = ConfigDict(extra="forbid")

    character_id: str
    character_name: str
    action: str
    emotion: Optional[str] = None
    visual_reference: Optional[str] = None


class PanelDialogue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    character_id: Optional[str] = None
    character_name: Optional[str] = None
    text: str = Field(min_length=1, max_length=1000)
    dialogue_type: DialogueType = DialogueType.SPEECH


class ComicPanel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    panel_number: int = Field(ge=1)
    scene_description: str = Field(min_length=5)
    background: str
    shot_type: PanelShotType = PanelShotType.MEDIUM_SHOT
    layout: PanelLayout = PanelLayout.SQUARE
    characters: list[PanelCharacter] = Field(default_factory=list)
    dialogue: list[PanelDialogue] = Field(default_factory=list)
    sound_effects: list[str] = Field(default_factory=list)
    camera_angle: Optional[str] = None
    lighting: Optional[str] = None
    visual_style: Optional[str] = None
    continuity_notes: Optional[str] = None


class PanelGenerationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    storyline_id: str
    chapter_number: int = Field(ge=1)
    chapter_title: str
    panel_count: int = Field(ge=1, le=100)
    visual_style: str = Field(min_length=2, max_length=200)
    additional_instructions: Optional[str] = None


class PanelGenerationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    storyline_id: str
    chapter_number: int
    panels: list[ComicPanel]
    total_panels: int
