from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4

from app.runtime.execution_mode import ExecutionMode


@dataclass(frozen=True)
class RuntimeContext:
    user_input: str
    request_id: str
    trace_id: str
    session_id: str | None = None
    execution_mode: ExecutionMode = ExecutionMode.SYNC
    metadata: dict[str, object] = field(default_factory=dict)

    @classmethod
    def new(
        cls,
        user_input: str,
        request_id: str | None = None,
        session_id: str | None = None,
        execution_mode: ExecutionMode = ExecutionMode.SYNC,
    ) -> RuntimeContext:
        final_request_id = request_id or f"req_{uuid4().hex}"
        return cls(
            user_input=user_input,
            request_id=final_request_id,
            trace_id=f"trace_{uuid4().hex}",
            session_id=session_id,
            execution_mode=execution_mode,
        )

