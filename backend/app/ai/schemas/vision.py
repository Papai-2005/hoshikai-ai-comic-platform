from pydantic import BaseModel, Field


class VisionAnalysisRequest(BaseModel):
    """Input for analyzing a comic page."""

    image_path: str = Field(min_length=1)
    page_number: int = Field(gt=0)
    extracted_text: str = ""
    model: str | None = None


class VisionAnalysisResponse(BaseModel):
    """Structured understanding of a comic page."""

    page_number: int = Field(gt=0)
    scene_description: str
    characters_detected: list[str] = Field(default_factory=list)
    actions_detected: list[str] = Field(default_factory=list)
    expressions_detected: list[str] = Field(default_factory=list)
    visual_style: str = ""
    additional_observations: list[str] = Field(default_factory=list)
    provider: str
    model: str
