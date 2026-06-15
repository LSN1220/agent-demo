from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from threading import Lock
from typing import Protocol
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.api.schemas.task import TaskStatusResponse
from app.infra.config.models import Settings
from app.infra.db.models import TaskRecord
from app.infra.db.session import create_session_factory


@dataclass(frozen=True)
class TaskSubmission:
    payload: str
    idempotency_key: str | None

    @property
    def payload_hash(self) -> str:
        return sha256(self.payload.encode("utf-8")).hexdigest()


class TaskStore(Protocol):
    """Minimal persistence contract used by the API and application layer.

    New backends, such as Redis-only status storage or a cloud database adapter,
    should implement these three methods and be wired in ``build_task_store``.
    Keeping callers on this protocol prevents application use cases from
    depending on SQLAlchemy or any other concrete persistence technology.
    """

    def submit(self, submission: TaskSubmission) -> TaskStatusResponse:
        ...

    def get(self, task_id: str) -> TaskStatusResponse:
        ...

    def request_cancel(self, task_id: str) -> TaskStatusResponse:
        ...


class InMemoryTaskStore:
    def __init__(self) -> None:
        self._tasks: dict[str, TaskStatusResponse] = {}
        self._idempotency_index: dict[str, tuple[str, str]] = {}
        self._lock = Lock()

    def submit(self, submission: TaskSubmission) -> TaskStatusResponse:
        with self._lock:
            if submission.idempotency_key:
                existing = self._idempotency_index.get(submission.idempotency_key)
                if existing is not None:
                    task_id, payload_hash = existing
                    if payload_hash != submission.payload_hash:
                        raise ValueError("idempotency_key was reused with a different payload")
                    return self._tasks[task_id]

            task_id = f"task_{uuid4().hex}"
            now = _now()
            status = TaskStatusResponse(
                task_id=task_id,
                idempotency_key=submission.idempotency_key,
                status="PENDING",
                stage="queued",
                progress_percent=0,
                message="Task accepted for asynchronous execution.",
                created_at=now,
                updated_at=now,
            )
            self._tasks[task_id] = status
            if submission.idempotency_key:
                self._idempotency_index[submission.idempotency_key] = (
                    task_id,
                    submission.payload_hash,
                )
            return status

    def get(self, task_id: str) -> TaskStatusResponse:
        try:
            return self._tasks[task_id]
        except KeyError as exc:
            raise KeyError(f"Task not found: {task_id}") from exc

    def request_cancel(self, task_id: str) -> TaskStatusResponse:
        current = self.get(task_id)
        updated = current.model_copy(
            update={
                "status": "CANCEL_REQUESTED",
                "message": "Cancel requested.",
                "updated_at": _now(),
            }
        )
        self._tasks[task_id] = updated
        return updated


class SQLAlchemyTaskStore:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def submit(self, submission: TaskSubmission) -> TaskStatusResponse:
        with self.session_factory() as session:
            if submission.idempotency_key:
                existing = session.scalar(
                    select(TaskRecord).where(TaskRecord.idempotency_key == submission.idempotency_key)
                )
                if existing is not None:
                    if existing.payload_hash != submission.payload_hash:
                        raise ValueError("idempotency_key was reused with a different payload")
                    return _record_to_response(existing)

            task_id = f"task_{uuid4().hex}"
            now = datetime.now(timezone.utc).replace(tzinfo=None)
            record = TaskRecord(
                task_id=task_id,
                idempotency_key=submission.idempotency_key,
                payload_hash=submission.payload_hash,
                status="PENDING",
                stage="queued",
                progress_percent=0,
                message="Task accepted for asynchronous execution.",
                created_at=now,
                updated_at=now,
            )
            session.add(record)
            session.commit()
            session.refresh(record)
            return _record_to_response(record)

    def get(self, task_id: str) -> TaskStatusResponse:
        with self.session_factory() as session:
            record = session.scalar(select(TaskRecord).where(TaskRecord.task_id == task_id))
            if record is None:
                raise KeyError(f"Task not found: {task_id}")
            return _record_to_response(record)

    def request_cancel(self, task_id: str) -> TaskStatusResponse:
        with self.session_factory() as session:
            record = session.scalar(select(TaskRecord).where(TaskRecord.task_id == task_id))
            if record is None:
                raise KeyError(f"Task not found: {task_id}")
            record.status = "CANCEL_REQUESTED"
            record.message = "Cancel requested."
            record.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            session.commit()
            session.refresh(record)
            return _record_to_response(record)


_DEFAULT_STORE = InMemoryTaskStore()
_CONFIGURED_STORE: TaskStore | None = None


def build_task_store(
    settings: Settings,
    session_factory: sessionmaker[Session] | None = None,
) -> TaskStore:
    backend = settings.tasks.store_backend.lower()
    if backend == "memory":
        return InMemoryTaskStore()
    if backend == "sqlalchemy":
        return SQLAlchemyTaskStore(session_factory or create_session_factory())
    raise ValueError(f"Unsupported task store backend: {settings.tasks.store_backend}")


def get_task_store(settings: Settings | None = None) -> TaskStore:
    """Return the process-wide task store selected by configuration.

    The default scaffold uses memory storage for frictionless local startup.
    Production deployments should set ``tasks.store_backend: sqlalchemy`` so
    task metadata survives API process restarts and can be shared by workers.
    """

    global _CONFIGURED_STORE
    if settings is None:
        return _DEFAULT_STORE
    if _CONFIGURED_STORE is None:
        _CONFIGURED_STORE = build_task_store(settings)
    return _CONFIGURED_STORE


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _record_to_response(record: TaskRecord) -> TaskStatusResponse:
    return TaskStatusResponse(
        task_id=record.task_id,
        idempotency_key=record.idempotency_key,
        status=record.status,
        stage=record.stage,
        progress_percent=record.progress_percent,
        message=record.message,
        result=None,
        error_code=record.error_code,
        error_message=record.error_message,
        created_at=record.created_at.isoformat() if record.created_at else None,
        updated_at=record.updated_at.isoformat() if record.updated_at else None,
    )
