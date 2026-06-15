from app.agents.task_agent import TaskAgent
from app.runtime.context import RuntimeContext


def test_task_agent_runs_time_tool_without_model_call():
    context = RuntimeContext.new(user_input="What time is it?", request_id="req_test")
    agent = TaskAgent.default()

    result = agent.invoke(context)

    assert result.status == "SUCCEEDED"
    assert "UTC" in result.final_output
    assert result.tool_calls[0]["tool_name"] == "time_tool"

