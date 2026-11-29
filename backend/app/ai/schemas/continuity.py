from typing import Literal

from pydantic import BaseModel, Field


class ContinuityIssue(BaseModel):
    """A potential story continuity problem or observation."""

    issue_type: str = Field(min_length=1)

    severity: Literal["info", "warning", "error"]

    description: str = Field(min_length=1)

    event_ids: list[str] = Field(default_factory=list)

    page_numbers: list[int] = Field(default_factory=list)

    evidence: list[str] = Field(default_factory=list)

    suggested_action: str | None = None


class StoryContinuityAnalysis(BaseModel):
    """Results of a rule-based story continuity review."""

    total_events: int = Field(ge=0)

    issues: list[ContinuityIssue] = Field(default_factory=list)

    potential_unresolved_threads: list[str] = Field(
        default_factory=list
    )
