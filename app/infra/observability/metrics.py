from __future__ import annotations

from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from starlette.responses import Response

REQUESTS_TOTAL = Counter("agent_scaffold_requests_total", "Total API requests observed")


def metrics_response() -> Response:
    REQUESTS_TOTAL.inc()
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

