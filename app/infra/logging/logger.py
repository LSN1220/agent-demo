from __future__ import annotations

import logging

try:
    import structlog
except ModuleNotFoundError:
    structlog = None


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if structlog is None:
        return
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
    )
