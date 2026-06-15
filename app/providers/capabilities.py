from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelCapabilities:
    chat: bool = True
    streaming: bool = False
    tool_calling: bool = False
    structured_output: bool = False
    embedding: bool = False

    @classmethod
    def from_mapping(cls, values: dict[str, bool]) -> ModelCapabilities:
        return cls(
            chat=bool(values.get("chat", False)),
            streaming=bool(values.get("streaming", False)),
            tool_calling=bool(values.get("tool_calling", False)),
            structured_output=bool(values.get("structured_output", False)),
            embedding=bool(values.get("embedding", False)),
        )

