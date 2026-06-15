from __future__ import annotations

from uuid import uuid4

from app.api.schemas.task import TaskStatusResponse


def build_knowledge_base() -> TaskStatusResponse:
    return TaskStatusResponse(
        task_id=f"kb_{uuid4().hex}",
        status="PENDING",
        stage="queued",
        progress_percent=0,
        message="Knowledge-base build accepted.",
    )

