from __future__ import annotations

import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.api.schemas.stream import AgentStreamRequest
from app.application.stream_agent import stream_agent

try:
    from sse_starlette.sse import EventSourceResponse
except ModuleNotFoundError:
    EventSourceResponse = None

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.post("/stream")
def stream(request: AgentStreamRequest):
    events = stream_agent(request)
    if EventSourceResponse is not None:
        return EventSourceResponse(events)

    def fallback():
        for event in events:
            yield f"event: {event['event']}\ndata: {event['data']}\n\n"

    return StreamingResponse(fallback(), media_type="text/event-stream")
