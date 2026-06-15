from __future__ import annotations

from app.api.schemas.task import TaskStatusResponse
from app.infra.config.resolver import get_settings
from app.infra.tasks.store import TaskStore, get_task_store


def get_task_status(task_id: str, store: TaskStore | None = None) -> TaskStatusResponse:
    task_store = store or get_task_store(get_settings())
    return task_store.get(task_id)
