from __future__ import annotations

from typing import Any, Literal, TypedDict

RunStatus = Literal["PENDING", "RUNNING", "SUCCEEDED", "FAILED", "CANCELLED"]


class CoreState(TypedDict):
    request_id: str
    session_id: str | None
    user_input: str
    messages: list[dict[str, Any]]
    final_output: str | None
    current_step: str | None
    status: RunStatus


class CapabilityState(TypedDict, total=False):
    tool_calls: list[dict[str, Any]]
    retrieval_results: list[dict[str, Any]]
    structured_response: dict[str, Any]
    model_route: str


class DebugState(TypedDict, total=False):
    trace_id: str
    node_timings: dict[str, float]
    token_usage: dict[str, int]
    tool_audit: list[dict[str, Any]]
    warnings: list[str]


class RuntimeState(CoreState, CapabilityState, DebugState):
    pass


def initial_state(request_id: str, trace_id: str, user_input: str, session_id: str | None) -> RuntimeState:
    return {
        "request_id": request_id,
        "trace_id": trace_id,
        "session_id": session_id,
        "user_input": user_input,
        "messages": [{"role": "user", "content": user_input}],
        "final_output": None,
        "current_step": None,
        "status": "PENDING",
        "tool_calls": [],
        "tool_audit": [],
        "warnings": [],
    }

