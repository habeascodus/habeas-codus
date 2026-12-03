# Capability Dossier: Legal MCP Server (agentic-ops/legal-mcp)

* **Repository:** [https://github.com/agentic-ops/legal-mcp](https://github.com/agentic-ops/legal-mcp)
* **Category:** `mcp-servers` · **Probe Type:** `mcp_protocol`
* **License:** `AGPL-3.0`
* **Assessed At (UTC):** `2026-12-02T05:03:51Z`
* **Target Commit SHA:** `e726301bfdc7d21c8c898bf8642e1cb7caa5eb53`
* **Execution Sandbox:** `host-venv (not isolated)`
* **Result:** `FAIL` · assertions passed: **0/4** · smoke-test score: 0.0/100
* **Scoring note:** only measured dimensions count; unmeasured ones are shown as `not measured`. This is a smoke test on a few synthetic fixtures, not an accuracy benchmark.
* **Ran Without Network Access (best effort, proxy-blocked):** `NO / NOT TESTED`
* **Cold Start / Probe Duration:** `1.23s` / `1.26s`

---

## Dimension Scorecard

| Dimension | Weight | Score |
| :--- | :---: | :---: |
| Reproducibility & Cold Start | 20% | 0.0 |
| Interface & Protocol Surface | 15% | 0.0 |
| Functional Checks (fraction of assertions passed) | 40% | 0.0 |
| Confidentiality & Offline Posture | 15% | not measured |
| Attorney Ergonomics & Provenance | 10% | not measured |

## Key Empirical Findings

* Cloned at commit `e726301bfd` in 1.23s, but stdio startup failed out-of-the-box.
* Root cause observed in stderr: Timed out waiting for JSON-RPC id=1 from ['/tmp/habeas-assessor-work/legal-mcp/.venv/bin/python', 'main.py', '--transport', 'stdio']. stderr='Traceback (most recent call last):\n  File "/private/tmp/habeas-assessor-work/legal-mcp/repo/main.py", line 20, in <module>\n    from mcp.server.fastmcp import FastMCP\n  File "/

## Probe Assertions

| Assertion | Result | Empirical Detail |
| :--- | :---: | :--- |
| `mcp_stdio_initialize_handshake` | **FAIL** | Server failed to boot over stdio: Timed out waiting for JSON-RPC id=1 from ['/tmp/habeas-assessor-work/legal-mcp/.venv/bin/python', 'main.py', '--transport', 'stdio']. stderr='Traceback (most recent call last):\n  File "/private/tmp/habeas-assessor-work/legal-mcp/repo/main.py", line 20, in <module>\n    from mcp.server.fastmcp impor |
| `mcp_surface_discovery` | **FAIL** | Skipped because server crashed during startup. |
| `offline_tool_execution_or_degradation` | **FAIL** | Skipped because server crashed during startup. |
| `structured_mcp_error_handling` | **FAIL** | Skipped because server crashed during startup. |

## Discovered Surface & Telemetry

```json
{
  "boot_error": "Timed out waiting for JSON-RPC id=1 from ['/tmp/habeas-assessor-work/legal-mcp/.venv/bin/python', 'main.py', '--transport', 'stdio']. stderr='Traceback (most recent call last):\\n  File \"/private/tmp/habeas-assessor-work/legal-mcp/repo/main.py\", line 20, in <module>\\n    from mcp.server.fastmcp import FastMCP\\n  File \"/private/tmp/habeas-assessor-work/legal-mcp/.venv/lib/python3.12/site-packages/mcp/server/fastmcp.py\", line 16, in <module>\\n    raise ModuleNotFoundError(_MESSAGE, name=__name__)\\nModuleNotFoundError: No module named \\'mcp.server.fastmcp\\'. This is mcp 2.x, where FastMCP was renamed to MCPServer (from mcp.server.mcpserver import MCPServer) and other APIs changed; see the migration guide at https://py.sdk.modelcontextprotocol.io/v2/migration/#fastmcp-renamed-to-mcpserver or pin \\'mcp<2\\' to keep running v1 code.\\n'"
}
```

_Raw JSON artifact: [`assessments/results/legal-mcp.json`](../results/legal-mcp.json)_
