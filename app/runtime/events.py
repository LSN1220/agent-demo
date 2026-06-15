from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


@dataclass(frozen=True)
class RuntimeEvent:
    event_id: str
    request_id: str
    trace_id: str
    type: str
    timestamp: str
    sequence: int
    payload: dict[str, Any]
    error: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "request_id": self.request_id,
            "trace_id": self.trace_id,
            "type": self.type,
            "timestamp": self.timestamp,
            "sequence": self.sequence,
            "payload": self.payload,
            "error": self.error,
        }


class EventEmitter:
    def __init__(self, request_id: str, trace_id: str) -> None:
        self.request_id = request_id
        self.trace_id = trace_id
        self._sequence = 0
        self.events: list[RuntimeEvent] = []

    def emit(
        self,
        event_type: str,
        payload: dict[str, Any] | None = None,
        error: dict[str, Any] | None = None,
    ) -> RuntimeEvent:
        self._sequence += 1
        event = RuntimeEvent(
            event_id=f"evt_{uuid4().hex}",
            request_id=self.request_id,
            trace_id=self.trace_id,
            type=event_type,
            timestamp=datetime.now(timezone.utc).isoformat(),
            sequence=self._sequence,
            payload=payload or {},
            error=error,
        )
        self.events.append(event)
        return event
