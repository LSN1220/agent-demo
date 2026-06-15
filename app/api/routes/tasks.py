from __future__ import annotations

from fastapi import APIRouter

from app.api.schemas.task import TaskStatusResponse, TaskSubmitRequest
from app.application.get_task_status import get_task_status
from app.application.submit_batch_task import submit_batch_task
from app.infra.config.resolver import get_settings
from app.infra.tasks.store import get_task_store

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("/submit", response_model=TaskStatusResponse)
def submit(request: TaskSubmitRequest) -> TaskStatusResponse:
    return submit_batch_task(request)


@router.get("/{task_id}", response_model=TaskStatusResponse)
def status(task_id: str) -> TaskStatusResponse:
    return get_task_status(task_id)


@router.post("/{task_id}/cancel", response_model=TaskStatusResponse)
def cancel(task_id: str) -> TaskStatusResponse:
    return get_task_store(get_settings()).request_cancel(task_id)
