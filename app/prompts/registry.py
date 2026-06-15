from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class PromptDefinition:
    agent_name: str
    prompt_name: str
    path: str
    version: str
    variables: list[str]
    body: str


class PromptRegistry:
    def __init__(self, prompts: dict[tuple[str, str], PromptDefinition]) -> None:
        self._prompts = prompts

    @classmethod
    def from_file(cls, path: str | Path) -> PromptRegistry:
        registry_path = Path(path)
        raw = yaml.safe_load(registry_path.read_text(encoding="utf-8")) or {}
        prompts: dict[tuple[str, str], PromptDefinition] = {}

        for agent_name, prompt_group in raw.items():
            for prompt_name, metadata in prompt_group.items():
                if "body" in metadata:
                    raise ValueError(
                        f"Prompt registry metadata for {agent_name}.{prompt_name} must not contain body"
                    )
                prompt_path = metadata["path"]
                body = Path(prompt_path).read_text(encoding="utf-8")
                definition = PromptDefinition(
                    agent_name=agent_name,
                    prompt_name=prompt_name,
                    path=prompt_path,
                    version=metadata["version"],
                    variables=list(metadata.get("variables", [])),
                    body=body,
                )
                prompts[(agent_name, prompt_name)] = definition

        return cls(prompts=prompts)

    def get(self, agent_name: str, prompt_name: str) -> PromptDefinition:
        try:
            return self._prompts[(agent_name, prompt_name)]
        except KeyError as exc:
            raise KeyError(f"Prompt is not registered: {agent_name}.{prompt_name}") from exc

