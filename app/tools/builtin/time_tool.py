from __future__ import annotations

from datetime import datetime, timezone

from app.tools.contracts import ToolResult


class TimeTool:
    name = "time_tool"
    risk_level = "low"

    def run(self) -> ToolResult:
        value = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        return ToolResult(content=f"Current time: {value}", metadata={"timezone": "UTC"})
