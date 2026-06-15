from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.providers.capabilities import ModelCapabilities


@dataclass(frozen=True)
class ChatResponse:
    content: str
    usage: dict[str, int]


class ChatModelAdapter(Protocol):
    provider: str
    model: str
    capabilities: ModelCapabilities

    def invoke(self, messages: list[dict[str, str]]) -> ChatResponse:
        raise NotImplementedError

