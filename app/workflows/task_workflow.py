from __future__ import annotations

from dataclasses import dataclass

from app.runtime.context import RuntimeContext
from app.runtime.events import EventEmitter
from app.runtime.state import RuntimeState, initial_state
from app.tools.registry import ToolRegistry


@dataclass(frozen=True)
class WorkflowResult:
    status: str
    final_output: str
    tool_calls: list[dict[str, object]]
    usage: dict[str, int]
    trace_id: str


class TaskWorkflow:
    def __init__(self, tools: ToolRegistry, chat_model=None, system_prompt: str | None = None) -> None:
        self.tools = tools
        self.chat_model = chat_model
        self.system_prompt = system_prompt

    def invoke(self, context: RuntimeContext) -> WorkflowResult:
        emitter = EventEmitter(context.request_id, context.trace_id)
        state = initial_state(context.request_id, context.trace_id, context.user_input, context.session_id)
        emitter.emit("run.started", {"input": context.user_input})
        state["status"] = "RUNNING"

        if _looks_like_time_request(context.user_input):
            emitter.emit("tool.started", {"tool_name": "time_tool"})
            tool = self.tools.get("time_tool")
            result = tool.run()
            call = {"tool_name": "time_tool", "content": result.content, "metadata": result.metadata}
            state["tool_calls"].append(call)
            state["final_output"] = result.content
            emitter.emit("tool.completed", call)
        elif self.chat_model is not None:
            emitter.emit("node.started", {"node": "model"})
            if self.system_prompt:
                state["messages"].insert(0, {"role": "system", "content": self.system_prompt})
            response = self.chat_model.invoke(state["messages"])
            state["final_output"] = response.content
            emitter.emit("node.completed", {"node": "model", "usage": response.usage})
        else:
            state["final_output"] = f"Task received: {context.user_input}"

        state["status"] = "SUCCEEDED"
        emitter.emit("run.completed", {"final_output": state["final_output"]})
        return _to_result(state)

    def stream(self, context: RuntimeContext):
        result = self.invoke(context)
        emitter = EventEmitter(context.request_id, context.trace_id)
        yield emitter.emit("run.started", {"input": context.user_input})
        yield emitter.emit("token.delta", {"text": result.final_output})
        yield emitter.emit("run.completed", {"final_output": result.final_output})


def _looks_like_time_request(value: str) -> bool:
    lowered = value.lower()
    return "time" in lowered or "几点" in value or "时间" in value


def _to_result(state: RuntimeState) -> WorkflowResult:
    return WorkflowResult(
        status=state["status"],
        final_output=state["final_output"] or "",
        tool_calls=list(state.get("tool_calls", [])),
        usage=state.get("token_usage", {}),
        trace_id=state["trace_id"],
    )
