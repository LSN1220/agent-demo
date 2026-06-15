from __future__ import annotations

from pathlib import Path

from app.tools.builtin.file_tool import FileTool
from app.tools.builtin.http_tool import HttpTool
from app.tools.builtin.time_tool import TimeTool
from app.tools.policy import ToolPolicySet


class ToolRegistry:
    def __init__(self, policies: ToolPolicySet) -> None:
        self.policies = policies
        self._tools = {
            "time_tool": TimeTool(),
            "http_tool": HttpTool(policies.require("http_tool")),
            "file_tool": FileTool(policies.require("file_tool")),
        }

    @classmethod
    def from_default_policy(cls) -> ToolRegistry:
        return cls(ToolPolicySet.from_file(Path("config/tool_policies.yaml")))

    def get(self, name: str):
        policy = self.policies.require(name)
        if not policy.enabled:
            raise PermissionError(f"Tool is disabled by policy: {name}")
        return self._tools[name]

