from __future__ import annotations

from pathlib import Path

from app.tools.contracts import ToolResult
from app.tools.policy import ToolPolicy


class FileTool:
    name = "file_tool"
    risk_level = "medium"

    def __init__(self, policy: ToolPolicy) -> None:
        self.policy = policy

    def read_text(self, path: str) -> ToolResult:
        if not self.policy.allows_read(path):
            raise PermissionError(f"File read is denied by policy: {path}")
        content = Path(path).read_text(encoding="utf-8")
        return ToolResult(content=content[:4000], metadata={"path": path})

    def write_text(self, path: str, content: str) -> ToolResult:
        if not self.policy.allows_write(path):
            raise PermissionError(f"File write is denied by policy: {path}")
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return ToolResult(content="written", metadata={"path": path})

