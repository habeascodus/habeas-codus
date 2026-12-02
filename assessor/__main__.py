"""CLI entrypoint for the habeas-codus Artex-inspired capability assessor."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from assessor.fixtures.build_fixtures import build_all as build_all_fixtures
from assessor.probes import PROBE_REGISTRY
from assessor.sandbox import provision_target
from assessor.schema import CapabilityReport, DimensionScores, TargetManifest

ROOT = Path(__file__).resolve().parent.parent
ASSESSOR_DIR = ROOT / "assessor"
TARGETS_DIR = ASSESSOR_DIR / "targets"
FIXTURES_DIR = ASSESSOR_DIR / "fixtures"
ASSESSMENTS_DIR = ROOT / "assessments"
RESULTS_DIR = ASSESSMENTS_DIR / "results"
REPORTS_DIR = ASSESSMENTS_DIR / "reports"


def load_targets() -> list[TargetManifest]:
    targets: list[TargetManifest] = []
    for path in sorted(TARGETS_DIR.glob("*.yaml")):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        targets.append(TargetManifest(**raw))
    return targets


def assess_one(manifest: TargetManifest, keep_work: bool = False) -> CapabilityReport:
    print(f"[assessor] Provisioning {manifest.slug} ({manifest.repo_url})...")
    env = provision_target(
        slug=manifest.slug,
        repo_url=manifest.repo_url,
        install_mode=manifest.install_mode,
        python_package=manifest.python_package,
        clean=not keep_work,
    )
    probe_fn = PROBE_REGISTRY[manifest.probe_type]
    print(f"[assessor] Running `{manifest.probe_type}` probe against {manifest.slug}...")
    outcome = probe_fn(manifest, env, FIXTURES_DIR)

    report = CapabilityReport(
        slug=manifest.slug,
        name=manifest.name,
        repo_url=manifest.repo_url,
        category=manifest.category,
        probe_type=manifest.probe_type,
        assessed_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        commit_sha=env.commit_sha,
        execution_mode=env.execution_mode,
        license=manifest.license,
        cold_start_seconds=env.cold_start_seconds,
        probe_duration_seconds=outcome["probe_duration_seconds"],
        status=outcome["status"],
        scores=outcome["scores"],
        overall_score=outcome["overall_score"],
        assertions=outcome["assertions"],
        discovered_surface=outcome["discovered_surface"],
        offline_verified=outcome["offline_verified"],
        summary_findings=outcome["summary_findings"],
    )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    result_path = RESULTS_DIR / f"{manifest.slug}.json"
    result_path.write_text(json.dumps(report.to_dict(), indent=2) + "\n", encoding="utf-8")
    print(
        f"[assessor] Completed {manifest.slug}: status={report.status} "
        f"score={report.overall_score}/100 -> {result_path.relative_to(ROOT)}"
    )
    return report


def render_report_md(data: dict[str, Any]) -> str:
    scores = data["scores"]
    lines = [
        f"# Capability Dossier: {data['name']}",
        "",
        f"* **Repository:** [{data['repo_url']}]({data['repo_url']})",
        f"* **Category:** `{data['category']}` · **Probe Type:** `{data['probe_type']}`",
        f"* **License:** `{data['license']}`",
        f"* **Assessed At (UTC):** `{data['assessed_at_utc']}`",
        f"* **Target Commit SHA:** `{data['commit_sha']}`",
        f"* **Execution Sandbox:** `{data['execution_mode']}`",
        f"* **Overall Capability Score:** **{data['overall_score']} / 100** (`{data['status']}`)",
        f"* **Offline / Air-Gapped Execution Verified:** `{'YES' if data['offline_verified'] else 'NO'}`",
        f"* **Cold Start / Probe Duration:** `{data['cold_start_seconds']}s` / `{data['probe_duration_seconds']}s`",
        "",
        "---",
        "",
        "## Dimension Scorecard",
        "",
        "| Dimension | Weight | Score |",
        "| :--- | :---: | :---: |",
        f"| Reproducibility & Cold Start | 20% | {scores['reproducibility']} |",
        f"| Interface & Protocol Surface | 15% | {scores['interface_surface']} |",
        f"| Functional Capability & Accuracy | 40% | {scores['functional_accuracy']} |",
        f"| Confidentiality & Offline Posture | 15% | {scores['confidentiality_posture']} |",
        f"| Attorney Ergonomics & Provenance | 10% | {scores['attorney_ergonomics']} |",
        "",
        "## Key Empirical Findings",
        "",
    ]
    for finding in data.get("summary_findings", []):
        lines.append(f"* {finding}")

    lines.extend(["", "## Probe Assertions", "", "| Assertion | Result | Empirical Detail |", "| :--- | :---: | :--- |"])
    for a in data.get("assertions", []):
        badge = "PASS" if a["passed"] else "FAIL"
        detail = str(a["detail"]).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| `{a['name']}` | **{badge}** | {detail} |")

    lines.extend(
        [
            "",
            "## Discovered Surface & Telemetry",
            "",
            "```json",
            json.dumps(data.get("discovered_surface", {}), indent=2),
            "```",
            "",
            f"_Raw JSON artifact: [`assessments/results/{data['slug']}.json`](../results/{data['slug']}.json)_",
            "",
        ]
    )
    return "\n".join(lines)


def render_index() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    result_files = sorted(RESULTS_DIR.glob("*.json"))
    rows: list[dict[str, Any]] = []
    for rf in result_files:
        data = json.loads(rf.read_text(encoding="utf-8"))
        rows.append(data)
        report_path = REPORTS_DIR / f"{data['slug']}.md"
        report_path.write_text(render_report_md(data), encoding="utf-8")

    lines = [
        "# Legal AI Capability Assessments (`assessor/`)",
        "",
        "Inspired by autonomous red-team harnesses like **ARTEX**—which provision software in isolated environments and chain probes to map capabilities—the `habeas-codus` capability assessor provisions open-source legal AI projects in clean sandboxes and tests **functional legal capability, MCP protocol conformance, offline confidentiality posture, and attorney ergonomics** against deterministic synthetic fixtures (rather than searching for security exploits).",
        "",
        "---",
        "",
        "## Live Assessment Matrix",
        "",
        "| Target | Category | License | Commit | Mode | Offline? | Score | Dossier |",
        "| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |",
    ]
    for d in sorted(rows, key=lambda x: x["overall_score"], reverse=True):
        short_sha = d["commit_sha"][:7]
        off = "Yes" if d["offline_verified"] else "No"
        lines.append(
            f"| [{d['name']}]({d['repo_url']}) | `{d['category']}` | `{d['license']}` | "
            f"`{short_sha}` | `{d['execution_mode']}` | {off} | **{d['overall_score']}** (`{d['status']}`) | "
            f"[Report](reports/{d['slug']}.md) |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4-Stage Assessment Pipeline",
            "",
            "1. **Provision & Cold Start (20%):** Clones repository HEAD in a clean sandbox (`docker-isolated` when Docker daemon is active, otherwise `uv-ephemeral-sandbox`), builds dependencies, and times startup.",
            "2. **Surface & Protocol Discovery (15%):** Introspects CLI entrypoints, Python modules, plugin manifests, or executes a live JSON-RPC 2.0 `stdio` MCP handshake (`initialize` -> `tools/list` -> `resources/list` -> `prompts/list`).",
            "3. **Synthetic Legal Fixture Probes (40%):** Executes deterministic assertions against [`assessor/fixtures/`](../assessor/fixtures/) (`saas_msa_v1_clean.docx`, `saas_msa_v2_counterparty.docx`, `sample_brief_citations.txt`, `playbook_rules.json`) including OOXML `w:ins`/`w:del` XML integrity verification.",
            "4. **Confidentiality & Attorney Ergonomics (15% + 10%):** Verifies air-gapped offline execution (`HTTP_PROXY`/`HTTPS_PROXY` blackholed, API keys cleared, or `--network none` in Docker) plus license clarity and auditability.",
            "",
            "## Re-Running Assessments Locally",
            "",
            "```bash",
            "# 1. Rebuild synthetic DOCX/brief/playbook fixtures",
            "python3 -m assessor build-fixtures",
            "",
            "# 2. List configured targets",
            "python3 -m assessor list",
            "",
            "# 3. Assess a single target or all targets and re-render dossiers",
            "python3 -m assessor run adeu",
            "python3 -m assessor run --all",
            "python3 -m assessor render-index",
            "```",
            "",
        ]
    )
    (ASSESSMENTS_DIR / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"[assessor] Rendered {len(rows)} dossiers and assessments/INDEX.md")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="assessor", description="habeas-codus Legal AI Capability Assessor")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List configured assessment targets.")
    sub.add_parser("build-fixtures", help="Generate synthetic legal DOCX/TXT/JSON fixtures.")

    run_p = sub.add_parser("run", help="Run capability assessment against target(s).")
    run_p.add_argument("slug", nargs="?", help="Target slug (omit when using --all).")
    run_p.add_argument("--all", action="store_true", help="Run all configured targets.")
    run_p.add_argument("--keep-work", action="store_true", help="Reuse existing sandbox clone.")

    sub.add_parser("render-index", help="Render Markdown reports and assessments/INDEX.md from results/*.json.")

    args = parser.parse_args(argv)
    targets = load_targets()
    by_slug = {t.slug: t for t in targets}

    if args.cmd == "list":
        for t in targets:
            print(f"{t.slug:22s} | {t.probe_type:14s} | {t.license:12s} | {t.repo_url}")
        return 0

    if args.cmd == "build-fixtures":
        created = build_all_fixtures()
        for p in created:
            print(f"Built {p.relative_to(ROOT)}")
        return 0

    if args.cmd == "run":
        if args.all:
            selected = targets
        elif args.slug:
            if args.slug not in by_slug:
                print(f"Unknown target '{args.slug}'. Available: {', '.join(by_slug)}", file=sys.stderr)
                return 2
            selected = [by_slug[args.slug]]
        else:
            print("Provide a target <slug> or --all.", file=sys.stderr)
            return 2

        for t in selected:
            assess_one(t, keep_work=args.keep_work)
        render_index()
        return 0

    if args.cmd == "render-index":
        render_index()
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
