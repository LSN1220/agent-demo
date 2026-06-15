from app.runtime.events import EventEmitter, RuntimeEvent


def test_event_emitter_assigns_monotonic_sequence_numbers():
    emitter = EventEmitter(request_id="req_1", trace_id="trace_1")

    first = emitter.emit("run.started", {"input": "hello"})
    second = emitter.emit("node.started", {"node": "model"})

    assert first.sequence == 1
    assert second.sequence == 2
    assert first.request_id == "req_1"
    assert first.trace_id == "trace_1"


def test_runtime_event_serializes_sse_envelope():
    event = RuntimeEvent(
        event_id="evt_1",
        request_id="req_1",
        trace_id="trace_1",
        type="tool.completed",
        timestamp="2026-06-11T00:00:00Z",
        sequence=3,
        payload={"tool": "time_tool"},
        error=None,
    )

    data = event.to_dict()

    assert data["event_id"] == "evt_1"
    assert data["type"] == "tool.completed"
    assert data["sequence"] == 3
    assert data["payload"] == {"tool": "time_tool"}

