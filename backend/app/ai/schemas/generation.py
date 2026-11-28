from typing import Literal

from pydantic import BaseModel, Field


class AIMessage(BaseModel):
    """A single message in an AI conversation."""

    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class TextGenerationRequest(BaseModel):
    """Provider-independent text generation request."""

    messages: list[AIMessage] = Field(min_length=1)
    model: str | None = None
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_output_tokens: int = Field(default=2000, gt=0)


class TextGenerationResponse(BaseModel):
    """Standardized response returned by an AI provider."""

    content: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    finish_reason: str | None = None
