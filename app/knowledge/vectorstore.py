from __future__ import annotations

from dataclasses import dataclass

from app.infra.config.resolver import get_settings


@dataclass(frozen=True)
class ChromaConnectionInfo:
    host: str
    port: int
    collection: str


def get_chroma_connection_info() -> ChromaConnectionInfo:
    settings = get_settings().chroma
    return ChromaConnectionInfo(host=settings.host, port=settings.port, collection=settings.collection)

