from __future__ import annotations

from app.api.schemas.task import TaskStatusResponse, TaskSubmitRequest
from app.infra.config.resolver import get_settings
from app.infra.tasks.store import TaskStore, TaskSubmission, get_task_store


def submit_batch_task(
    request: TaskSubmitRequest,
    store: TaskStore | None = None,
) -> TaskStatusResponse:
    task_store = store or get_task_store(get_settings())
    return task_store.submit(
        TaskSubmission(payload=request.input, idempotency_key=request.idempotency_key)
    )
