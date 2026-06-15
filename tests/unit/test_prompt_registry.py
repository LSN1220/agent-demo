from app.prompts.registry import PromptRegistry


def test_prompt_registry_loads_prompt_body_from_file():
    registry = PromptRegistry.from_file("config/prompt_registry.yaml")

    prompt = registry.get("task_agent", "system")

    assert prompt.version == "v1"
    assert "task-execution agent" in prompt.body
    assert prompt.path == "app/prompts/task_agent/system.md"


def test_prompt_registry_rejects_inline_prompt_body(tmp_path):
    registry_file = tmp_path / "prompt_registry.yaml"
    registry_file.write_text(
        """
task_agent:
  system:
    path: app/prompts/task_agent/system.md
    version: v1
    body: this should not be here
""".strip(),
        encoding="utf-8",
    )

    try:
        PromptRegistry.from_file(registry_file)
    except ValueError as exc:
        message = str(exc)
    else:
        raise AssertionError("Expected inline prompt body to be rejected")

    assert "body" in message

