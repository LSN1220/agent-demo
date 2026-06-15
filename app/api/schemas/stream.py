from __future__ import annotations

from pydantic import BaseModel, Field


class AgentStreamRequest(BaseModel):
    input: str = Field(min_length=1)
    session_id: str | None = None
    overrides: dict[str, object] = Field(default_factory=dict)

