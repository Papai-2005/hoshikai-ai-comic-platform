
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ImageFormat(str, Enum):
    PNG = "png"
    JPEG = "jpeg"
    WEBP = "webp"


class ImageGenerationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(min_length=5, max_length=12000)
    negative_prompt: Optional[str] = None
    width: int = Field(default=1024, ge=256, le=2048)
    height: int = Field(default=1024, ge=256, le=2048)
    seed: Optional[int] = None
    format: ImageFormat = ImageFormat.PNG


class ImageGenerationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    image_path: str
    format: ImageFormat
    width: int
    height: int
    seed: Optional[int] = None
    provider: str
    model: Optional[str] = None
