
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CharacterVisualReference(BaseModel):
    model_config = ConfigDict(extra="forbid")

    character_id: str
    character_name: str
    reference_image_path: Optional[str] = None
    appearance_description: str = Field(min_length=5)
    hair_description: Optional[str] = None
    eye_description: Optional[str] = None
    clothing_description: Optional[str] = None
    distinguishing_features: list[str] = Field(default_factory=list)
    art_style: Optional[str] = None


class VisualConsistencyContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    visual_style: str
    references: list[CharacterVisualReference] = Field(default_factory=list)
    consistency_instructions: str
