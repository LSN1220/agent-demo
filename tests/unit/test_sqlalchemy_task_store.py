import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.infra.db.models import Base
from app.infra.tasks.store import SQLAlchemyTaskStore, TaskSubmission


def make_store() -> SQLAlchemyTaskStore:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    return SQLAlchemyTaskStore(session_factory=session_factory)


def test_sqlalchemy_task_store_reuses_same_idempotency_key_for_same_payload():
    store = make_store()
    submission = TaskSubmission(payload="do work", idempotency_key="idem-db-1")

    first = store.submit(submission)
    second = store.submit(submission)

    assert first.task_id == second.task_id
    assert second.status == "PENDING"
    assert second.stage == "queued"


def test_sqlalchemy_task_store_rejects_same_key_for_different_payload():
    store = make_store()

    store.submit(TaskSubmission(payload="first", idempotency_key="idem-db-2"))

    with pytest.raises(ValueError, match="idempotency_key"):
        store.submit(TaskSubmission(payload="second", idempotency_key="idem-db-2"))


def test_sqlalchemy_task_store_cancel_updates_existing_task():
    store = make_store()
    created = store.submit(TaskSubmission(payload="run", idempotency_key="idem-db-3"))

    cancelled = store.request_cancel(created.task_id)
    fetched = store.get(created.task_id)

    assert cancelled.status == "CANCEL_REQUESTED"
    assert fetched.status == "CANCEL_REQUESTED"
    assert fetched.message == "Cancel requested."

