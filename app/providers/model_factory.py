from __future__ import annotations

from app.infra.config.models import Settings
from app.providers.capabilities import ModelCapabilities
from app.providers.chat.deepseek_compatible import DeepSeekCompatibleChatAdapter


def create_chat_model(settings: Settings) -> DeepSeekCompatibleChatAdapter:
    provider = settings.model.default_chat_provider
    provider_settings = settings.model.providers[provider]
    return DeepSeekCompatibleChatAdapter(
        model=settings.model.default_chat_model,
        base_url=provider_settings.base_url,
        api_key=provider_settings.api_key,
        capabilities=ModelCapabilities.from_mapping(provider_settings.capabilities),
    )

