from __future__ import annotations

import os
import re
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

from app.infra.config.models import Settings

_ENV_PATTERN = re.compile(r"^\$\{(?P<name>[A-Z0-9_]+)\}$")


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def _resolve_env(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _resolve_env(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_resolve_env(item) for item in value]
    if isinstance(value, str):
        match = _ENV_PATTERN.match(value)
        if match:
            env_value = os.getenv(match.group("name"))
            return env_value if env_value not in (None, "") else None
    return value


def _drop_none_values(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: cleaned
            for key, item in value.items()
            if (cleaned := _drop_none_values(item)) is not None
        }
    if isinstance(value, list):
        return [_drop_none_values(item) for item in value]
    return value


def load_settings(config_dir: Path | str = "config") -> Settings:
    config_path = Path(config_dir)
    base = _load_yaml(config_path / "settings.yaml")
    env = os.getenv("APP_ENV", base.get("app", {}).get("env", "dev"))
    env_values = _load_yaml(config_path / f"settings.{env}.yaml")
    merged = _deep_merge(base, env_values)
    return Settings.model_validate(_drop_none_values(_resolve_env(merged)))
