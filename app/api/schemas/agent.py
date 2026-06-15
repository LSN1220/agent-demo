from __future__ import annotations

from pydantic import BaseModel, Field


class AgentRunRequest(BaseModel):
    input: str = Field(min_length=1)
    session_id: str | None = None
    overrides: dict[str, object] = Field(default_factory=dict)


class AgentRunResponse(BaseModel):
    request_id: str
    trace_id: str
    status: str
    final_output: str
    tool_calls_summary: list[dict[str, object]]
    usage: dict[str, int]

