import json

import httpx

from app.providers.capabilities import ModelCapabilities
from app.providers.chat.deepseek_compatible import DeepSeekCompatibleChatAdapter


def test_deepseek_adapter_calls_openai_compatible_chat_completions():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["authorization"] = request.headers["authorization"]
        captured["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "hello from model"}}],
                "usage": {
                    "prompt_tokens": 4,
                    "completion_tokens": 3,
                    "total_tokens": 7,
                },
            },
        )

    adapter = DeepSeekCompatibleChatAdapter(
        model="deepseek-v4-pro",
        base_url="https://deepseek.example/v1",
        api_key="secret-key",
        capabilities=ModelCapabilities(chat=True),
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )

    response = adapter.invoke([{"role": "user", "content": "hello"}])

    assert captured["url"] == "https://deepseek.example/v1/chat/completions"
    assert captured["authorization"] == "Bearer secret-key"
    assert captured["body"]["model"] == "deepseek-v4-pro"
    assert captured["body"]["messages"] == [{"role": "user", "content": "hello"}]
    assert response.content == "hello from model"
    assert response.usage == {"input_tokens": 4, "output_tokens": 3, "total_tokens": 7}


def test_deepseek_adapter_uses_deterministic_fallback_without_api_key():
    adapter = DeepSeekCompatibleChatAdapter(
        model="deepseek-v4-pro",
        base_url="",
        api_key="",
        capabilities=ModelCapabilities(chat=True),
    )

    response = adapter.invoke([{"role": "user", "content": "hello"}])

    assert response.content == "[deepseek-v4-pro] hello"
    assert response.usage["total_tokens"] > 0

