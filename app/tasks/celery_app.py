from __future__ import annotations

from celery import Celery

from app.infra.config.resolver import get_settings

settings = get_settings()

celery_app = Celery(
    "agent_scaffold",
    broker=settings.redis.url,
    backend=settings.redis.url,
)

