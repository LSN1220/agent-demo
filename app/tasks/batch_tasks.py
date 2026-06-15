from __future__ import annotations

from app.tasks.celery_app import celery_app


@celery_app.task(name="agent_scaffold.batch.echo")
def echo_task(value: str) -> dict[str, str]:
    return {"value": value}

