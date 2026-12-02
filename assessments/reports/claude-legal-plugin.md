# Capability Dossier: Anthropic Knowledge Work Legal Plugin

* **Repository:** [https://github.com/anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins)
* **Category:** `agent-skills-playbooks` · **Probe Type:** `skill_pack`
* **License:** `Apache-2.0`
* **Assessed At (UTC):** `2026-12-02T04:59:43Z`
* **Target Commit SHA:** `7c79abd1e3d642ae1c56c128d65c9e818d121c33`
* **Execution Sandbox:** `static-ephemeral-sandbox`
* **Overall Capability Score:** **97.2 / 100** (`PASS`)
* **Offline / Air-Gapped Execution Verified:** `YES`
* **Cold Start / Probe Duration:** `0.88s` / `0.0s`

---

## Dimension Scorecard

| Dimension | Weight | Score |
| :--- | :---: | :---: |
| Reproducibility & Cold Start | 20% | 100.0 |
| Interface & Protocol Surface | 15% | 90.0 |
| Functional Capability & Accuracy | 40% | 100.0 |
| Confidentiality & Offline Posture | 15% | 95.0 |
| Attorney Ergonomics & Provenance | 10% | 95.0 |

## Key Empirical Findings

* Inspected `legal/` plugin at commit `7c79abd1e3` across 11 Markdown files.
* Provides structured Green/Yellow/Red contract & NDA triage prompts with local playbook support, requiring an LLM agent runtime (Claude Cowork / Claude Code / MCP client) to execute.

## Probe Assertions

| Assertion | Result | Empirical Detail |
| :--- | :---: | :--- |
| `valid_plugin_manifest_structure` | **PASS** | Found valid `.claude-plugin/plugin.json` and 11 Markdown skill/doc files |
| `playbook_triage_and_clause_coverage` | **PASS** | Covers Green/Yellow/Red escalation tiers and 3/3 playbook clause domains (['limitation of liability', 'intellectual property indemnification', 'governing law and venue']) |
| `local_playbook_customization_and_disclaimer` | **PASS** | Supports local Markdown playbook configuration and includes attorney verification notice |
| `mcp_connector_definitions_present` | **PASS** | Inspectable `.mcp.json` declares 7 connector entries: ['atlassian', 'box', 'docusign', 'egnyte', 'gmail', 'google calendar', 'slack'] |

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
