# Capability Dossier: Anthropic Knowledge Work Legal Plugin

* **Repository:** [https://github.com/anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins)
* **Category:** `agent-skills-playbooks` · **Probe Type:** `skill_pack`
* **License:** `Apache-2.0`
* **Assessed At (UTC):** `2026-12-03T02:26:43Z`
* **Target Commit SHA:** `7c79abd1e3d642ae1c56c128d65c9e818d121c33`
* **Execution Sandbox:** `static-read-only (no install, no execution)`
* **Result:** `STATIC` · assertions passed: **4/4** · smoke-test score: n/a
* **Scoring note:** only measured dimensions count; unmeasured ones are shown as `not measured`. This is a smoke test on a few synthetic fixtures, not an accuracy benchmark.
* **Ran Without Network Access (best effort, proxy-blocked):** `NO / NOT TESTED`
* **Cold Start / Probe Duration:** `1.17s` / `0.0s`

---

## Dimension Scorecard

| Dimension | Weight | Score |
| :--- | :---: | :---: |
| Reproducibility & Cold Start | 20% | not measured |
| Interface & Protocol Surface | 15% | not measured |
| Functional Checks (fraction of assertions passed) | 40% | not measured |
| Confidentiality & Offline Posture | 15% | not measured |
| Attorney Ergonomics & Provenance | 10% | not measured |

## Key Empirical Findings

* Inspected `legal/` plugin at commit `7c79abd1e3` across 11 Markdown files.
* Static check only: 4/4 structure checks found expected files and keywords. Skill output quality (e.g. contract-review accuracy) was NOT tested; that needs an LLM run against graded fixtures.

## Probe Assertions

| Assertion | Result | Empirical Detail |
| :--- | :---: | :--- |
| `structure_plugin_manifest_present` | **PASS** | Found valid `.claude-plugin/plugin.json` and 11 Markdown skill/doc files |
| `structure_mentions_triage_tiers_and_clause_topics` | **PASS** | Covers Green/Yellow/Red escalation tiers and 3/3 playbook clause domains (['limitation of liability', 'intellectual property indemnification', 'governing law and venue']) |
| `structure_mentions_playbook_and_disclaimer` | **PASS** | Supports local Markdown playbook configuration and includes attorney verification notice |
| `structure_mcp_connector_file_present` | **PASS** | Inspectable `.mcp.json` declares 7 connector entries: ['atlassian', 'box', 'docusign', 'egnyte', 'gmail', 'google calendar', 'slack'] |

## Discovered Surface & Telemetry

```json
{
  "markdown_files": [
    "CONNECTORS.md",
    "README.md",
    "skills/brief/SKILL.md",
    "skills/compliance-check/SKILL.md",
    "skills/legal-response/SKILL.md",
    "skills/legal-risk-assessment/SKILL.md",
    "skills/meeting-briefing/SKILL.md",
    "skills/review-contract/SKILL.md",
    "skills/signature-request/SKILL.md",
    "skills/triage-nda/SKILL.md",
    "skills/vendor-check/SKILL.md"
  ],
  "plugin_manifest": {
    "name": "legal",
    "version": "1.3.0",
    "description": "Speed up contract review, NDA triage, and compliance workflows for in-house legal teams. Draft legal briefs, organize precedent research, and manage institutional knowledge.",
    "author": {
      "name": "Anthropic"
    }
  },
  "mcp_connectors": [
    "atlassian",
    "box",
    "docusign",
    "egnyte",
    "gmail",
    "google calendar",
    "slack"
  ]
}
```

_Raw JSON artifact: [`assessments/results/claude-legal-plugin.json`](../results/claude-legal-plugin.json)_
