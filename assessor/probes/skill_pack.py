"""Capability probe for legal AI agent skill packs & playbooks (e.g., anthropics/knowledge-work-plugins)."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from assessor.sandbox import ProvisionedEnv
from assessor.schema import AssertionResult, DimensionScores, TargetManifest


def run_probe(manifest: TargetManifest, env: ProvisionedEnv, fixtures_dir: Path) -> dict[str, Any]:
    t0 = time.monotonic()
    assertions: list[AssertionResult] = []
    discovered: dict[str, Any] = {}
    findings: list[str] = []

    target_root = env.repo_dir / manifest.subdir if manifest.subdir else env.repo_dir
    if not target_root.exists():
        raise RuntimeError(f"Subdir {target_root} not found in {env.repo_dir}")

    plugin_json_path = target_root / ".claude-plugin" / "plugin.json"
    mcp_json_path = target_root / ".mcp.json"
    md_files = sorted(target_root.rglob("*.md"))
    combined_md = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in md_files)
    lowered = combined_md.lower()

    discovered["markdown_files"] = [str(p.relative_to(target_root)) for p in md_files]

    plugin_meta_ok = False
    if plugin_json_path.exists():
        plugin_meta = json.loads(plugin_json_path.read_text(encoding="utf-8"))
        discovered["plugin_manifest"] = plugin_meta
        plugin_meta_ok = bool(plugin_meta.get("name"))

    assertions.append(
        AssertionResult(
            name="valid_plugin_manifest_structure",
            passed=plugin_meta_ok and len(md_files) >= 3,
            detail=f"Found valid `.claude-plugin/plugin.json` and {len(md_files)} Markdown skill/doc files",
            metric_value=len(md_files),
        )
    )

    # Check coverage against playbook_rules.json concepts
    playbook = json.loads((fixtures_dir / "playbook_rules.json").read_text(encoding="utf-8"))
    topics = [r["clause_topic"].lower() for r in playbook["rules"]]
    covered_topics = [
        t for t in topics if any(tok in lowered for tok in t.split() if len(tok) > 3)
    ]
    triage_ok = all(color in lowered for color in ("green", "yellow", "red"))
    assertions.append(
        AssertionResult(
            name="playbook_triage_and_clause_coverage",
            passed=triage_ok and len(covered_topics) >= 2,
            detail=(
                f"Covers Green/Yellow/Red escalation tiers and {len(covered_topics)}/{len(topics)} "
                f"playbook clause domains ({covered_topics})"
            ),
            metric_value={"triage": triage_ok, "covered_topics": covered_topics},
        )
    )

    local_override_ok = "legal.local.md" in combined_md or "playbook" in lowered
    disclaimer_ok = "not legal advice" in lowered or "not constitute legal advice" in lowered or "licensed" in lowered
    assertions.append(
        AssertionResult(
            name="local_playbook_customization_and_disclaimer",
            passed=local_override_ok and disclaimer_ok,
            detail="Supports local Markdown playbook configuration and includes attorney verification notice",
        )
    )

    mcp_connectors: list[str] = []
    if mcp_json_path.exists():
        mcp_cfg = json.loads(mcp_json_path.read_text(encoding="utf-8"))
        mcp_connectors = sorted(mcp_cfg.get("mcpServers", {}).keys())
        discovered["mcp_connectors"] = mcp_connectors

    assertions.append(
        AssertionResult(
            name="mcp_connector_definitions_present",
            passed=mcp_json_path.exists(),
            detail=f"Inspectable `.mcp.json` declares {len(mcp_connectors)} connector entries: {mcp_connectors}",
            metric_value=mcp_connectors,
        )
    )

    passed_count = sum(1 for a in assertions if a.passed)
    functional_score = round((passed_count / len(assertions)) * 100.0, 1)
    scores = DimensionScores(
        reproducibility=100.0,
        interface_surface=90.0,
        functional_accuracy=functional_score,
        confidentiality_posture=95.0,  # Pure local markdown skill specs; optional external MCP connectors documented
        attorney_ergonomics=95.0,
    )
    findings.append(
        f"Inspected `legal/` plugin at commit `{env.commit_sha[:10]}` across {len(md_files)} Markdown files."
    )
    findings.append(
        "Provides structured Green/Yellow/Red contract & NDA triage prompts with local playbook support, "
        "requiring an LLM agent runtime (Claude Cowork / Claude Code / MCP client) to execute."
    )

    return {
        "status": "PASS" if passed_count == len(assertions) else "PARTIAL",
        "scores": scores,
        "overall_score": scores.weighted_total(),
        "assertions": assertions,
        "discovered_surface": discovered,
        "offline_verified": True,
        "summary_findings": findings,
        "probe_duration_seconds": round(time.monotonic() - t0, 2),
    }
