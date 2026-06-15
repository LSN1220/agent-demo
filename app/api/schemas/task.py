from __future__ import annotations

from pydantic import BaseModel, Field


class TaskSubmitRequest(BaseModel):
    input: str = Field(min_length=1)
    idempotency_key: str | None = None


class TaskStatusResponse(BaseModel):
    task_id: str
    idempotency_key: str | None = None
    status: str
    stage: str | None = None
    progress_percent: int = 0
    message: str | None = None
    result: dict[str, object] | None = None
    error_code: str | None = None
    error_message: str | None = None
    created_at: str | None = None
    updated_at: str | None = None

