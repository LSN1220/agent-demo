from __future__ import annotations

from functools import lru_cache

from app.infra.config.loader import load_settings
from app.infra.config.models import Settings


@lru_cache
def get_settings() -> Settings:
    return load_settings()

