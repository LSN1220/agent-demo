from __future__ import annotations

from sqlalchemy.orm import Session

from app.infra.db.models import TaskRecord


class TaskRecordRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_pending(self, task_id: str, idempotency_key: str | None = None) -> TaskRecord:
        record = TaskRecord(task_id=task_id, idempotency_key=idempotency_key, status="PENDING")
        self.session.add(record)
        self.session.flush()
        return record

