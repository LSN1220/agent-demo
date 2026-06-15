from __future__ import annotations

from app.tasks.celery_app import celery_app


@celery_app.task(name="agent_scaffold.knowledge.build")
def build_knowledge_task() -> dict[str, str]:
    return {"status": "accepted"}

