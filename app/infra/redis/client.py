from __future__ import annotations

from redis import Redis

from app.infra.config.resolver import get_settings


def create_redis_client() -> Redis:
    return Redis.from_url(get_settings().redis.url, decode_responses=True)

