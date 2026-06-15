from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class ToolResult:
    content: str
    metadata: dict[str, Any]


class Tool(Protocol):
    name: str
    risk_level: str

    def run(self, **kwargs: Any) -> ToolResult:
        raise NotImplementedError

