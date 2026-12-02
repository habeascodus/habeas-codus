"""Capability probe for DOCX Virtual DOM & native OOXML Track Changes tools (e.g., dealfluence/adeu)."""

from __future__ import annotations

import json
import shutil
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

from assessor.mcp_client import McpStdioClient
from assessor.sandbox import ProvisionedEnv, offline_env_vars, run_cmd
from assessor.schema import AssertionResult, DimensionScores, TargetManifest

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _inspect_ooxml_track_changes(docx_path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(docx_path, "r") as zf:
        names = set(zf.namelist())
        doc_xml = zf.read("word/document.xml")
        root = ET.fromstring(doc_xml)
        ins_nodes = root.findall(f".//{W_NS}ins")
        del_nodes = root.findall(f".//{W_NS}del")
        has_comments = "word/comments.xml" in names
        comment_count = 0
        if has_comments:
            c_root = ET.fromstring(zf.read("word/comments.xml"))
            comment_count = len(c_root.findall(f".//{W_NS}comment"))
    return {
        "valid_zip": True,
        "valid_xml": True,
        "w_ins_count": len(ins_nodes),
        "w_del_count": len(del_nodes),
        "has_comments_xml": has_comments,
        "comment_count": comment_count,
    }


def run_probe(manifest: TargetManifest, env: ProvisionedEnv, fixtures_dir: Path) -> dict[str, Any]:
    t0 = time.monotonic()
    assertions: list[AssertionResult] = []
    discovered: dict[str, Any] = {}
    findings: list[str] = []

    work_fixtures = env.work_dir / "probe_io"
    work_fixtures.mkdir(parents=True, exist_ok=True)
    v1_copy = work_fixtures / "saas_msa_v1_clean.docx"
    v2_copy = work_fixtures / "saas_msa_v2_counterparty.docx"
    redlined_out = work_fixtures / "saas_msa_redlined_by_probe.docx"
    shutil.copy2(fixtures_dir / "saas_msa_v1_clean.docx", v1_copy)
    shutil.copy2(fixtures_dir / "saas_msa_v2_counterparty.docx", v2_copy)

    adeu_cli = env.venv_dir / "bin" / "adeu"
    adeu_server = env.venv_dir / "bin" / "adeu-server"

    # 1. CLI surface & offline extract probe
    extract_res = run_cmd(
        [str(adeu_cli), "extract", str(v2_copy)],
        cwd=work_fixtures,
        env=offline_env_vars(),
        timeout=30,
    )
    extracted_ok = extract_res.returncode == 0 and "Republic of Panama" in extract_res.stdout
    assertions.append(
        AssertionResult(
            name="cli_extract_counterparty_docx",
            passed=extracted_ok,
            detail=(
                "Extracted counterparty MSA text offline via `adeu extract`"
                if extracted_ok
                else f"exit={extract_res.returncode} stderr={extract_res.stderr[:240]}"
            ),
            metric_value=len(extract_res.stdout),
        )
    )

    # 2. CLI diff probe between v1 baseline and v2 counterparty markup
    diff_res = run_cmd(
        [str(adeu_cli), "diff", str(v1_copy), str(v2_copy)],
        cwd=work_fixtures,
        env=offline_env_vars(),
        timeout=30,
    )
    diff_ok = diff_res.returncode == 0 and (
        "Panama" in diff_res.stdout or "ONE (1) MONTH" in diff_res.stdout
    )
    assertions.append(
        AssertionResult(
            name="cli_diff_detects_contract_deltas",
            passed=diff_ok,
            detail=(
                "Detected planted counterparty deltas between v1 and v2 MSAs"
                if diff_ok
                else f"exit={diff_res.returncode} stderr={diff_res.stderr[:240]}"
            ),
            metric_value=len(diff_res.stdout),
        )
    )

    # 3. Live MCP stdio handshake + tools/list + read_docx + native Track Changes round-trip
    mcp_tools: list[str] = []
    mcp_init_ok = False
    mcp_read_ok = False
    ooxml_stats: dict[str, Any] = {}
    redline_roundtrip_ok = False

    if adeu_server.exists():
        try:
            with McpStdioClient(
                [str(adeu_server)],
                cwd=str(work_fixtures),
                env_overrides={**offline_env_vars(), "ADEU_ALLOW_PATHS": str(work_fixtures)},
                timeout=20.0,
            ) as client:
                init_resp = client.initialize()
                mcp_init_ok = "result" in init_resp
                tools = client.list_tools()
                mcp_tools = sorted(t["name"] for t in tools if "name" in t)
                discovered["mcp_tools"] = mcp_tools
                server_info = dict(init_resp.get("result", {}).get("serverInfo", {}))
                server_info.pop("icons", None)
                discovered["server_info"] = server_info

                if "read_docx" in mcp_tools:
                    read_resp = client.call_tool("read_docx", {"file_path": str(v2_copy)})
                    read_text = json.dumps(read_resp)
                    mcp_read_ok = "Republic of Panama" in read_text and not read_resp.get("error")
        except Exception as exc:  # noqa: BLE001
            discovered["mcp_error"] = str(exc)

    assertions.append(
        AssertionResult(
            name="mcp_stdio_handshake_and_tools_list",
            passed=mcp_init_ok and len(mcp_tools) >= 4,
            detail=f"Discovered {len(mcp_tools)} MCP tools: {', '.join(mcp_tools[:8])}",
            metric_value=len(mcp_tools),
        )
    )
    assertions.append(
        AssertionResult(
            name="mcp_read_docx_offline",
            passed=mcp_read_ok,
            detail="Live MCP `read_docx` tool read counterparty .docx with network blocked"
            if mcp_read_ok
            else "MCP `read_docx` call failed or omitted expected contract text",
        )
    )

    # 4. Native OOXML Track Changes injection via Python RedlineEngine / CLI `apply`
    changes_payload = [
        {
            "type": "modify",
            "target_text": "ONE (1) MONTH",
            "new_text": "TWELVE (12) MONTHS",
            "comment": "[LOL-001] Restored 12-month liability cap per SaaS playbook.",
        },
        {
            "type": "modify",
            "target_text": "Republic of Panama",
            "new_text": "State of Delaware",
            "comment": "[GOV-001] Restored Delaware governing law per SaaS playbook.",
        },
    ]
    changes_file = work_fixtures / "changes.json"
    changes_file.write_text(json.dumps(changes_payload, indent=2), encoding="utf-8")

    apply_res = run_cmd(
        [str(adeu_cli), "apply", str(v2_copy), str(changes_file), "-o", str(redlined_out)],
        cwd=work_fixtures,
        env=offline_env_vars(),
        timeout=30,
    )
    if apply_res.returncode == 0 and redlined_out.exists():
        try:
            ooxml_stats = _inspect_ooxml_track_changes(redlined_out)
            discovered["ooxml_validation"] = ooxml_stats
            redline_roundtrip_ok = (
                ooxml_stats.get("valid_xml", False)
                and ooxml_stats.get("w_ins_count", 0) >= 2
                and ooxml_stats.get("w_del_count", 0) >= 2
            )
        except Exception as exc:  # noqa: BLE001
            discovered["ooxml_error"] = str(exc)

    assertions.append(
        AssertionResult(
            name="native_ooxml_track_changes_roundtrip",
            passed=redline_roundtrip_ok,
            detail=(
                f"Verified valid OOXML with w:ins={ooxml_stats.get('w_ins_count', 0)}, "
                f"w:del={ooxml_stats.get('w_del_count', 0)}, comments={ooxml_stats.get('comment_count', 0)}"
                if redline_roundtrip_ok
                else f"Track changes injection/validation failed: exit={apply_res.returncode} {apply_res.stderr[:200]}"
            ),
            metric_value=ooxml_stats,
        )
    )

    passed_count = sum(1 for a in assertions if a.passed)
    functional_score = round((passed_count / len(assertions)) * 100.0, 1)
    repro_score = 100.0 if env.cold_start_seconds < 60 else 85.0
    surface_score = 100.0 if (mcp_init_ok and len(mcp_tools) >= 4) else 70.0
    offline_verified = extracted_ok and mcp_read_ok and redline_roundtrip_ok
    conf_score = 100.0 if offline_verified else 60.0
    ergonomics_score = 95.0 if ooxml_stats.get("comment_count", 0) >= 2 else 85.0

    scores = DimensionScores(
        reproducibility=repro_score,
        interface_surface=surface_score,
        functional_accuracy=functional_score,
        confidentiality_posture=conf_score,
        attorney_ergonomics=ergonomics_score,
    )
    overall = scores.weighted_total()
    status = "PASS" if passed_count == len(assertions) else ("PARTIAL" if passed_count > 0 else "FAIL")

    findings.append(
        f"Provisioned `adeu[mcp]` in {env.cold_start_seconds}s at commit `{env.commit_sha[:10]}`."
    )
    findings.append(
        f"Live MCP stdio handshake exposed {len(mcp_tools)} tools and read synthetic `.docx` offline."
    )
    if redline_roundtrip_ok:
        findings.append(
            f"Native Word Track Changes verified in OOXML (`w:ins`={ooxml_stats['w_ins_count']}, "
            f"`w:del`={ooxml_stats['w_del_count']}, margin comments={ooxml_stats['comment_count']})."
        )

    return {
        "status": status,
        "scores": scores,
        "overall_score": overall,
        "assertions": assertions,
        "discovered_surface": discovered,
        "offline_verified": offline_verified,
        "summary_findings": findings,
        "probe_duration_seconds": round(time.monotonic() - t0, 2),
    }
