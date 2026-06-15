from __future__ import annotations

from typing import Protocol

from app.runtime.context import RuntimeContext
from app.workflows.task_workflow import WorkflowResult


class Agent(Protocol):
    def invoke(self, context: RuntimeContext) -> WorkflowResult:
        raise NotImplementedError

