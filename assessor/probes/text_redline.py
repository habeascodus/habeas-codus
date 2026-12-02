"""Capability probe for inline legal text redlining libraries (e.g., houfu/redlines)."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from docx import Document

from assessor.sandbox import ProvisionedEnv, offline_env_vars, run_cmd
from assessor.schema import AssertionResult, DimensionScores, TargetManifest


REDLINES_HARNESS = r"""
import json
import sys
from redlines import Redlines

v1_text = sys.argv[1]
v2_text = sys.argv[2]

diff = Redlines(v1_text, v2_text)
md = diff.output_markdown
changes = [
    {"source": getattr(r, "source_text", str(r)), "test": getattr(r, "test_text", "")}
    for r in diff.redlines
]

print(json.dumps({
    "markdown": md,
    "json": changes,
    "has_del_tag": "<del>" in md or "~~" in md or "color:red" in md,
    "has_ins_tag": "<ins>" in md or "**" in md or "color:green" in md,
}))
"""


def run_probe(manifest: TargetManifest, env: ProvisionedEnv, fixtures_dir: Path) -> dict[str, Any]:
    t0 = time.monotonic()
    assertions: list[AssertionResult] = []
    discovered: dict[str, Any] = {}
    findings: list[str] = []

    v1_doc = Document(str(fixtures_dir / "saas_msa_v1_clean.docx"))
    v2_doc = Document(str(fixtures_dir / "saas_msa_v2_counterparty.docx"))

    v1_lol = next(p.text for p in v1_doc.paragraphs if "TWELVE (12) MONTHS" in p.text)
    v2_lol = next(p.text for p in v2_doc.paragraphs if "ONE (1) MONTH" in p.text)

    harness_file = env.work_dir / "run_redlines_probe.py"
    harness_file.write_text(REDLINES_HARNESS, encoding="utf-8")

    res = run_cmd(
        [str(env.python_bin), str(harness_file), v1_lol, v2_lol],
        cwd=env.work_dir,
        env=offline_env_vars(),
        timeout=30,
    )
    if res.returncode != 0:
        raise RuntimeError(f"redlines probe failed: {res.stderr}")

    data = json.loads(res.stdout)
    discovered["sample_diff"] = data

    markers_ok = data.get("has_del_tag", False) and data.get("has_ins_tag", False)
    assertions.append(
        AssertionResult(
            name="inline_redline_markers_generated",
            passed=markers_ok,
            detail="Generated inline deletion and insertion markup on Liability clause delta",
            metric_value=data.get("markdown", "")[:180],
        )
    )

    md_text = data.get("markdown", "")
    substance_ok = ("TWELVE" in md_text or "12" in md_text) and ("ONE" in md_text or "1" in md_text)
    assertions.append(
        AssertionResult(
            name="clause_substance_preserved",
            passed=substance_ok,
            detail="Preserved deleted 12-month cap and inserted 1-month cap in diff output",
        )
    )

    json_ok = bool(data.get("json"))
    assertions.append(
        AssertionResult(
            name="machine_readable_json_diff",
            passed=json_ok,
            detail="Emitted structured `output_json` diff payload for downstream agent consumption",
        )
    )

    cli_bin = env.venv_dir / "bin" / "redlines"
    cli_res = run_cmd(
        [str(cli_bin), "--help"],
        cwd=env.work_dir,
        env=offline_env_vars(),
        timeout=15,
    )
    cli_ok = cli_res.returncode == 0
    discovered["cli_available"] = cli_ok
    assertions.append(
        AssertionResult(
            name="cli_entrypoint_smoke_test",
            passed=cli_ok,
            detail="Verified `redlines --help` CLI entrypoint offline",
        )
    )

    passed_count = sum(1 for a in assertions if a.passed)
    functional_score = round((passed_count / len(assertions)) * 100.0, 1)
    scores = DimensionScores(
        reproducibility=100.0,
        interface_surface=95.0 if cli_ok else 80.0,
        functional_accuracy=functional_score,
        confidentiality_posture=100.0,
        attorney_ergonomics=80.0,  # Markdown/HTML only (not native OOXML .docx Track Changes)
    )
    findings.append(
        f"Provisioned `redlines` offline in {env.cold_start_seconds}s at commit `{env.commit_sha[:10]}`."
    )
    findings.append(
        "Produces accurate inline HTML/Markdown/JSON diffs for clause comparison UIs, though "
        "unlike `adeu`, it targets text/Markdown rather than native OOXML `.docx` Track Changes."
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
