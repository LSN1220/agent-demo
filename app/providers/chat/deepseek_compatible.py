from __future__ import annotations

import httpx

from app.providers.base import ChatResponse
from app.providers.capabilities import ModelCapabilities


class DeepSeekCompatibleChatAdapter:
    provider = "deepseek"

    def __init__(
        self,
        model: str,
        base_url: str,
        api_key: str,
        capabilities: ModelCapabilities,
        client: httpx.Client | None = None,
        timeout_seconds: int = 60,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.capabilities = capabilities
        self.client = client or httpx.Client(timeout=timeout_seconds)

    def invoke(self, messages: list[dict[str, str]]) -> ChatResponse:
        if self.base_url and self.api_key:
            return self._invoke_remote(messages)
        return self._invoke_fallback(messages)

    def _invoke_remote(self, messages: list[dict[str, str]]) -> ChatResponse:
        response = self.client.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={"model": self.model, "messages": messages},
        )
        response.raise_for_status()
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
        usage = payload.get("usage", {})
        return ChatResponse(
            content=content,
            usage={
                "input_tokens": int(usage.get("prompt_tokens", 0)),
                "output_tokens": int(usage.get("completion_tokens", 0)),
                "total_tokens": int(usage.get("total_tokens", 0)),
            },
        )

    def _invoke_fallback(self, messages: list[dict[str, str]]) -> ChatResponse:
        latest = messages[-1]["content"] if messages else ""
        return ChatResponse(
            content=f"[{self.model}] {latest}",
            usage={
                "input_tokens": len(latest.split()),
                "output_tokens": 1,
                "total_tokens": len(latest.split()) + 1,
            },
        )
