from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml


def _normalize_path(path: str) -> Path:
    return Path(path).resolve()


@dataclass(frozen=True)
class ToolPolicy:
    name: str
    enabled: bool
    risk_level: str = "medium"
    timeout_seconds: int = 10
    allowed_methods: list[str] = field(default_factory=list)
    allowed_domains: list[str] = field(default_factory=list)
    read_roots: list[str] = field(default_factory=list)
    write_roots: list[str] = field(default_factory=list)

    def allows_http_request(self, method: str, url: str) -> bool:
        if not self.enabled:
            return False
        parsed = urlparse(url)
        method_allowed = method.upper() in {item.upper() for item in self.allowed_methods}
        domain_allowed = parsed.hostname in set(self.allowed_domains)
        return method_allowed and domain_allowed

    def allows_read(self, path: str) -> bool:
        return self._is_under_allowed_root(path, self.read_roots)

    def allows_write(self, path: str) -> bool:
        return self._is_under_allowed_root(path, self.write_roots)

    def _is_under_allowed_root(self, path: str, roots: list[str]) -> bool:
        if not self.enabled:
            return False
        candidate = _normalize_path(path)
        for root in roots:
            root_path = _normalize_path(root)
            try:
                candidate.relative_to(root_path)
                return True
            except ValueError:
                continue
        return False


@dataclass(frozen=True)
class ToolPolicySet:
    policies: dict[str, ToolPolicy]

    @classmethod
    def from_file(cls, path: Path) -> ToolPolicySet:
        with path.open("r", encoding="utf-8") as file:
            raw = yaml.safe_load(file) or {}
        policies: dict[str, ToolPolicy] = {}
        for name, values in raw.get("tools", {}).items():
            policies[name] = ToolPolicy(name=name, **_policy_values(values))
        return cls(policies=policies)

    def require(self, name: str) -> ToolPolicy:
        try:
            return self.policies[name]
        except KeyError as exc:
            raise KeyError(f"Tool policy is not configured: {name}") from exc


def _policy_values(values: dict[str, Any]) -> dict[str, Any]:
    return {
        "enabled": bool(values.get("enabled", False)),
        "risk_level": values.get("risk_level", "medium"),
        "timeout_seconds": int(values.get("timeout_seconds", 10)),
        "allowed_methods": list(values.get("allowed_methods", [])),
        "allowed_domains": list(values.get("allowed_domains", [])),
        "read_roots": list(values.get("read_roots", [])),
        "write_roots": list(values.get("write_roots", [])),
    }

