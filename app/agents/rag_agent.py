from __future__ import annotations

from dataclasses import dataclass

from app.workflows.rag_workflow import RagAnswer, RagWorkflow


@dataclass
class RagAgent:
    workflow: RagWorkflow

    @classmethod
    def default(cls) -> RagAgent:
        return cls(workflow=RagWorkflow())

    def answer(self, question: str, contexts: list[str]) -> RagAnswer:
        return self.workflow.answer(question, contexts)

