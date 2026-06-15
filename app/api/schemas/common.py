from __future__ import annotations

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    error_code: str
    message: str
    request_id: str | None = None
    trace_id: str | None = None
    details: dict[str, object] | None = None

