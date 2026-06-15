from __future__ import annotations

from typing import Any

from app.infra.config.models import Settings

ALLOWED_OVERRIDES = {"model_name", "temperature", "max_tokens", "workflow_variant"}
FORBIDDEN_OVERRIDES = {"api_key", "base_url", "redis_url", "database_url", "tool_root_path"}


def apply_request_overrides(settings: Settings, overrides: dict[str, Any]) -> Settings:
    forbidden = sorted(set(overrides) & FORBIDDEN_OVERRIDES)
    unknown = sorted(set(overrides) - ALLOWED_OVERRIDES - FORBIDDEN_OVERRIDES)
    if forbidden or unknown:
        blocked = forbidden + unknown
        raise ValueError(f"Request override fields are not allowed: {', '.join(blocked)}")

    model_updates: dict[str, Any] = {}
    if "model_name" in overrides:
        model_updates["default_chat_model"] = overrides["model_name"]
    if "temperature" in overrides:
        model_updates["temperature"] = overrides["temperature"]
    if "max_tokens" in overrides:
        model_updates["max_tokens"] = overrides["max_tokens"]

    return settings.model_copy(
        update={"model": settings.model.model_copy(update=model_updates)},
        deep=True,
    )

