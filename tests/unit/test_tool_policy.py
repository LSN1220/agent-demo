from pathlib import Path

from app.tools.policy import ToolPolicySet


def test_http_policy_allows_configured_get_domain():
    policies = ToolPolicySet.from_file(Path("config/tool_policies.yaml"))

    policy = policies.require("http_tool")

    assert policy.enabled is True
    assert policy.allows_http_request("GET", "https://api.example.com/v1/status") is True
    assert policy.allows_http_request("POST", "https://api.example.com/v1/status") is False
    assert policy.allows_http_request("GET", "https://evil.example.net") is False


def test_file_policy_rejects_paths_outside_allowed_roots():
    policies = ToolPolicySet.from_file(Path("config/tool_policies.yaml"))
    policy = policies.require("file_tool")

    assert policy.allows_read("./workspace_data/input.txt") is True
    assert policy.allows_write("./workspace_data/output/result.txt") is True
    assert policy.allows_read("../secrets.txt") is False
    assert policy.allows_write("./workspace_data/private.txt") is False

