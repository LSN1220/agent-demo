from __future__ import annotations

from app.infra.config.models import Settings
from app.providers.model_factory import create_chat_model


class ProviderRegistry:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def chat_model(self):
        return create_chat_model(self.settings)

