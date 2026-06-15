from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class AppSettings(BaseModel):
    name: str = "agent-scaffold"
    env: str = "dev"
    debug: bool = True


class ApiSettings(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000


class ProviderSettings(BaseModel):
    base_url: str = ""
    api_key: str = ""
    capabilities: dict[str, bool] = Field(default_factory=dict)


class ModelSettings(BaseModel):
    default_chat_provider: str = "deepseek"
    default_chat_model: str = "deepseek-v4-pro"
    default_embedding_model: str = "BAAI/bge-m3"
    temperature: float = 0.2
    max_tokens: int = 1024
    providers: dict[str, ProviderSettings] = Field(default_factory=dict)


class RedisSettings(BaseModel):
    url: str = "redis://localhost:6379/0"
    task_status_ttl_seconds: int = 86400
    session_ttl_seconds: int = 3600


class TaskSettings(BaseModel):
    # memory: zero-dependency local/dev mode.
    # sqlalchemy: durable task metadata backed by the configured database.
    store_backend: Literal["memory", "sqlalchemy"] = "memory"


class DatabaseSettings(BaseModel):
    url: str = "postgresql+psycopg://agent:agent@localhost:5432/agent_scaffold"


class ChromaSettings(BaseModel):
    host: str = "localhost"
    port: int = 8001
    collection: str = "agent_scaffold"


class SseSettings(BaseModel):
    max_stream_duration_seconds: int = 120
    max_concurrent_streams: int = 20
    max_events_per_run: int = 1000
    model_stream_timeout_seconds: int = 60
    tool_call_timeout_seconds: int = 15


class ObservabilitySettings(BaseModel):
    json_logging: bool = True
    prometheus_enabled: bool = True
    otel_trace_context_enabled: bool = True


class Settings(BaseModel):
    app: AppSettings = Field(default_factory=AppSettings)
    api: ApiSettings = Field(default_factory=ApiSettings)
    model: ModelSettings = Field(default_factory=ModelSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    tasks: TaskSettings = Field(default_factory=TaskSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    chroma: ChromaSettings = Field(default_factory=ChromaSettings)
    sse: SseSettings = Field(default_factory=SseSettings)
    observability: ObservabilitySettings = Field(default_factory=ObservabilitySettings)

    def with_updates(self, updates: dict[str, Any]) -> Settings:
        return self.model_copy(update=updates, deep=True)
