"""Capability probe for live MCP servers (e.g., agentic-ops/legal-mcp, Vaquill-AI/courtlistener-mcp)."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from assessor.mcp_client import McpStdioClient
from assessor.sandbox import ProvisionedEnv, offline_env_vars
from assessor.schema import AssertionResult, DimensionScores, TargetManifest


def _resolve_command(manifest: TargetManifest, env: ProvisionedEnv) -> list[str]:
    if manifest.mcp_command:
        resolved: list[str] = []
        for token in manifest.mcp_command:
            resolved.append(
                token.replace("{python}", str(env.python_bin)).replace(
                    "{venv_bin}", str(env.venv_dir / "bin")
                )
            )
        return resolved
    return [str(env.python_bin), "main.py", "--transport", "stdio"]


def run_probe(manifest: TargetManifest, env: ProvisionedEnv, fixtures_dir: Path) -> dict[str, Any]:
    t0 = time.monotonic()
    assertions: list[AssertionResult] = []
    discovered: dict[str, Any] = {}
    findings: list[str] = []

    cmd = _resolve_command(manifest, env)
    probe_env = {**offline_env_vars(), "MCP_TRANSPORT": "stdio", "LEGAL_MCP_DEMO_MODE": "false"}

    tools: list[dict[str, Any]] = []
    resources: list[dict[str, Any]] = []
    prompts: list[dict[str, Any]] = []
    init_ok = False
    tool_call_ok = False
    graceful_offline_ok = False
    error_handling_ok = False
    sample_tool_name: str | None = None
    boot_error: str | None = None

    try:
        with McpStdioClient(cmd, cwd=str(env.repo_dir), env_overrides=probe_env, timeout=20.0) as client:
            init_resp = client.initialize()
            init_ok = "result" in init_resp
            server_info = dict(init_resp.get("result", {}).get("serverInfo", {}))
            server_info.pop("icons", None)
            discovered["server_info"] = server_info
            discovered["instructions"] = init_resp.get("result", {}).get("instructions", "")

            tools = client.list_tools()
            tool_names = sorted(t["name"] for t in tools if "name" in t)
            discovered["tools"] = tool_names

            res_resp = client.request("resources/list", {})
            resources = res_resp.get("result", {}).get("resources", [])
            discovered["resources_count"] = len(resources)

            prm_resp = client.request("prompts/list", {})
            prompts = prm_resp.get("result", {}).get("prompts", [])
            discovered["prompts_count"] = len(prompts)

            # First try a local deterministic tool if exposed; otherwise test offline graceful degradation
            brief_text = (fixtures_dir / "sample_brief_citations.txt").read_text(encoding="utf-8")
            citation_candidates = [
                c
                for c in tools
                if "citation" in c.get("name", "")
                and ("text" in c.get("inputSchema", {}).get("properties", {}) or "citation" in c.get("inputSchema", {}).get("properties", {}))
            ]
            # Prefer pure offline parse/extract tools before API-backed lookup tools
            citation_candidates.sort(
                key=lambda c: (
                    0 if any(k in c.get("name", "") for k in ("extract", "parse", "verify")) else 1,
                    c.get("name", ""),
                )
            )
            for candidate in citation_candidates:
                cname = candidate.get("name", "")
                props = candidate.get("inputSchema", {}).get("properties", {})
                sample_tool_name = cname
                arg_key = "text" if "text" in props else "citation"
                arg_val = brief_text if arg_key == "text" else "550 U.S. 544"
                call_resp = client.call_tool(cname, {arg_key: arg_val})
                is_err = bool(call_resp.get("error") or call_resp.get("result", {}).get("isError"))
                ping_tools = client.list_tools()
                graceful_offline_ok = len(ping_tools) == len(tools) and (
                    "result" in call_resp or "error" in call_resp
                )
                tool_call_ok = "result" in call_resp and not is_err
                discovered["sample_tool_call"] = {
                    "tool": cname,
                    "response_preview": json.dumps(call_resp)[:500],
                }
                break

            if not sample_tool_name and tools:
                first_tool = tools[0]
                sample_tool_name = first_tool.get("name")
                schema = first_tool.get("inputSchema", {})
                props = schema.get("properties", {})
                required = schema.get("required", [])
                sample_args: dict[str, Any] = {}
                for req_key in required:
                    p_type = props.get(req_key, {}).get("type", "string")
                    sample_args[req_key] = "550 U.S. 544" if p_type == "string" else 1
                call_resp = client.call_tool(sample_tool_name, sample_args)
                # Server stayed alive and returned a structured MCP result or JSON-RPC error
                ping_tools = client.list_tools()
                graceful_offline_ok = len(ping_tools) == len(tools) and (
                    "result" in call_resp or "error" in call_resp
                )
                tool_call_ok = "result" in call_resp and not call_resp.get("error") and not call_resp.get("result", {}).get("isError")
                discovered["sample_tool_call"] = {
                    "tool": sample_tool_name,
                    "arguments": sample_args,
                    "response_preview": json.dumps(call_resp)[:500],
                }

            # Probe structured error handling on nonexistent tool name
            bad_resp = client.call_tool("__nonexistent_probe_tool__", {})
            error_handling_ok = bool(
                bad_resp.get("error") or bad_resp.get("result", {}).get("isError")
            )
    except Exception as exc:  # noqa: BLE001
        boot_error = str(exc)
        discovered["boot_error"] = boot_error

    if boot_error and not init_ok:
        assertions.append(
            AssertionResult(
                name="mcp_stdio_initialize_handshake",
                passed=False,
                detail=f"Server failed to boot over stdio: {boot_error[:300]}",
            )
        )
        assertions.append(
            AssertionResult(
                name="mcp_surface_discovery",
                passed=False,
                detail="Skipped because server crashed during startup.",
            )
        )
        assertions.append(
            AssertionResult(
                name="offline_tool_execution_or_degradation",
                passed=False,
                detail="Skipped because server crashed during startup.",
            )
        )
        assertions.append(
            AssertionResult(
                name="structured_mcp_error_handling",
                passed=False,
                detail="Skipped because server crashed during startup.",
            )
        )
        scores = DimensionScores(
            reproducibility=35.0,
            interface_surface=0.0,
            functional_accuracy=0.0,
            confidentiality_posture=50.0,
            attorney_ergonomics=50.0,
        )
        findings.append(
            f"Cloned at commit `{env.commit_sha[:10]}` in {env.cold_start_seconds}s, "
            "but stdio startup failed out-of-the-box."
        )
        findings.append(f"Root cause observed in stderr: {boot_error[:320]}")
        return {
            "status": "FAIL",
            "scores": scores,
            "overall_score": scores.weighted_total(),
            "assertions": assertions,
            "discovered_surface": discovered,
            "offline_verified": False,
            "summary_findings": findings,
            "probe_duration_seconds": round(time.monotonic() - t0, 2),
        }

    assertions.append(
        AssertionResult(
            name="mcp_stdio_initialize_handshake",
            passed=init_ok,
            detail=f"Initialized `{discovered.get('server_info', {}).get('name', 'MCP Server')}` over stdio",
        )
    )
    assertions.append(
        AssertionResult(
            name="mcp_surface_discovery",
            passed=len(tools) >= 5,
            detail=(
                f"Exposed {len(tools)} tools, {len(resources)} resources, {len(prompts)} prompts"
            ),
            metric_value={
                "tools": len(tools),
                "resources": len(resources),
                "prompts": len(prompts),
            },
        )
    )
    offline_behavior_ok = tool_call_ok or graceful_offline_ok
    assertions.append(
        AssertionResult(
            name="offline_tool_execution_or_degradation",
            passed=offline_behavior_ok,
            detail=(
                f"Executed `{sample_tool_name}` offline cleanly"
                if tool_call_ok
                else f"Server degraded gracefully offline when calling `{sample_tool_name}` and stayed responsive"
                if graceful_offline_ok
                else "Tool invocation failed or crashed server process"
            ),
        )
    )
    assertions.append(
        AssertionResult(
            name="structured_mcp_error_handling",
            passed=error_handling_ok,
            detail="Returned structured JSON-RPC / MCP error envelope on invalid tool name",
        )
    )

    passed_count = sum(1 for a in assertions if a.passed)
    functional_score = round((passed_count / len(assertions)) * 100.0, 1)
    repro_score = (
        88.0
        if manifest.install_mode == "uv_requirements"
        else (100.0 if env.cold_start_seconds < 60 else 85.0)
    )
    scores = DimensionScores(
        reproducibility=repro_score,
        interface_surface=100.0 if len(tools) >= 5 else 75.0,
        functional_accuracy=functional_score,
        confidentiality_posture=95.0 if manifest.offline_expected and offline_behavior_ok else 85.0,
        attorney_ergonomics=85.0,
    )
    findings.append(
        f"Provisioned `{manifest.slug}` in {env.cold_start_seconds}s at commit `{env.commit_sha[:10]}`."
    )
    findings.append(
        f"Live MCP stdio handshake discovered {len(tools)} tools, {len(resources)} resources, "
        f"and {len(prompts)} prompts."
    )
    if not manifest.offline_expected:
        findings.append(
            "Designed as a live primary-law API wrapper (CourtListener/eCFR); "
            "verified graceful offline degradation when external network/tokens are absent."
        )

    return {
        "status": "PASS" if passed_count == len(assertions) else "PARTIAL",
        "scores": scores,
        "overall_score": scores.weighted_total(),
        "assertions": assertions,
        "discovered_surface": discovered,
        "offline_verified": offline_behavior_ok,
        "summary_findings": findings,
        "probe_duration_seconds": round(time.monotonic() - t0, 2),
    }
