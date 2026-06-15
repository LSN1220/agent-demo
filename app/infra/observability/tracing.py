from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator


@contextmanager
def trace_boundary(_name: str) -> Iterator[None]:
    # Integration point for OpenTelemetry spans. Kept intentionally light in v1.
    yield

