from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RagAnswer:
    answer: str
    sources: list[dict[str, str]]


class RagWorkflow:
    def answer(self, question: str, contexts: list[str]) -> RagAnswer:
        if not contexts:
            return RagAnswer(answer="No retrieved context is available for this question.", sources=[])
        joined = "\n".join(contexts[:3])
        return RagAnswer(answer=f"Based on retrieved context:\n{joined}\n\nQuestion: {question}", sources=[])

