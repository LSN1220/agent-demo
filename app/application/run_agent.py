from __future__ import annotations

from app.agents.task_agent import TaskAgent
from app.api.schemas.agent import AgentRunRequest, AgentRunResponse
from app.infra.config.loader import load_settings
from app.runtime.context import RuntimeContext
from app.runtime.request_overrides import apply_request_overrides


def run_agent(request: AgentRunRequest) -> AgentRunResponse:
    settings = apply_request_overrides(load_settings(), request.overrides)
    context = RuntimeContext.new(user_input=request.input, session_id=request.session_id)
    agent = TaskAgent.default()
    result = agent.invoke(context)
    return AgentRunResponse(
        request_id=context.request_id,
        trace_id=result.trace_id,
        status=result.status,
        final_output=result.final_output,
        tool_calls_summary=result.tool_calls,
        usage=result.usage or {"configured_max_tokens": settings.model.max_tokens},
    )

