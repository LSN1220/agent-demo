import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.application.get_task_status import get_task_status
from app.application.submit_batch_task import submit_batch_task
from app.api.schemas.task import TaskSubmitRequest
from app.infra.config.models import Settings, TaskSettings
from app.infra.db.models import Base
from app.infra.tasks.store import InMemoryTaskStore, SQLAlchemyTaskStore, build_task_store


def test_submit_with_same_idempotency_key_returns_same_task_id():
    store = InMemoryTaskStore()
    request = TaskSubmitRequest(input="summarize this", idempotency_key="idem-1")

    first = submit_batch_task(request, store=store)
    second = submit_batch_task(request, store=store)

    assert first.task_id == second.task_id
    assert second.status == "PENDING"


def test_submit_with_same_idempotency_key_and_different_payload_conflicts():
    store = InMemoryTaskStore()

    submit_batch_task(TaskSubmitRequest(input="first", idempotency_key="idem-1"), store=store)

    with pytest.raises(ValueError, match="idempotency_key"):
        submit_batch_task(TaskSubmitRequest(input="second", idempotency_key="idem-1"), store=store)


def test_cancel_sets_cancel_requested_for_existing_task():
    store = InMemoryTaskStore()
    created = submit_batch_task(TaskSubmitRequest(input="run", idempotency_key="idem-2"), store=store)

    cancelled = store.request_cancel(created.task_id)
    fetched = get_task_status(created.task_id, store=store)

    assert cancelled.status == "CANCEL_REQUESTED"
    assert fetched.status == "CANCEL_REQUESTED"
    assert fetched.message == "Cancel requested."


def test_build_task_store_defaults_to_memory_backend():
    store = build_task_store(Settings())

    assert isinstance(store, InMemoryTaskStore)


def test_build_task_store_can_select_sqlalchemy_backend():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)

    store = build_task_store(
        Settings(tasks=TaskSettings(store_backend="sqlalchemy")),
        session_factory=session_factory,
    )

    assert isinstance(store, SQLAlchemyTaskStore)
