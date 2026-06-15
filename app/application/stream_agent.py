from __future__ import annotations

import json

from app.agents.task_agent import TaskAgent
from app.api.schemas.stream import AgentStreamRequest
from app.runtime.context import RuntimeContext
from app.runtime.execution_mode import ExecutionMode


def stream_agent(request: AgentStreamRequest):
    context = RuntimeContext.new(
        user_input=request.input,
        session_id=request.session_id,
        execution_mode=ExecutionMode.STREAM,
    )
    agent = TaskAgent.default()
    for event in agent.stream(context):
        yield {"event": event.type, "data": json.dumps(event.to_dict(), ensure_ascii=False)}

