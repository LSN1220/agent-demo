from __future__ import annotations

import httpx

from app.tools.contracts import ToolResult
from app.tools.policy import ToolPolicy


class HttpTool:
    name = "http_tool"
    risk_level = "medium"

    def __init__(self, policy: ToolPolicy) -> None:
        self.policy = policy

    def run(self, url: str, method: str = "GET") -> ToolResult:
        if not self.policy.allows_http_request(method, url):
            raise PermissionError(f"HTTP request is denied by policy: {method} {url}")
        response = httpx.request(method, url, timeout=self.policy.timeout_seconds)
        response.raise_for_status()
        return ToolResult(content=response.text[:4000], metadata={"status_code": response.status_code})

