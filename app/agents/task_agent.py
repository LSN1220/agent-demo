from __future__ import annotations

from dataclasses import dataclass

from app.infra.config.loader import load_settings
from app.prompts.registry import PromptRegistry
from app.providers.model_factory import create_chat_model
from app.runtime.context import RuntimeContext
from app.tools.registry import ToolRegistry
from app.workflows.task_workflow import TaskWorkflow, WorkflowResult


@dataclass
class TaskAgent:
    workflow: TaskWorkflow

    @classmethod
    def default(cls) -> TaskAgent:
        settings = load_settings()
        tools = ToolRegistry.from_default_policy()
        chat_model = create_chat_model(settings)
        prompt = PromptRegistry.from_file("config/prompt_registry.yaml").get("task_agent", "system")
        return cls(
            workflow=TaskWorkflow(
                tools=tools,
                chat_model=chat_model,
                system_prompt=prompt.body,
            )
        )

    def invoke(self, context: RuntimeContext) -> WorkflowResult:
        return self.workflow.invoke(context)

    def stream(self, context: RuntimeContext):
        return self.workflow.stream(context)
