# Legal AI Capability Assessments (`assessor/`)

Inspired by autonomous red-team harnesses like **ARTEX**—which provision software in isolated environments and chain probes to map capabilities—the `habeas-codus` capability assessor provisions open-source legal AI projects in clean sandboxes and tests **functional legal capability, MCP protocol conformance, offline confidentiality posture, and attorney ergonomics** against deterministic synthetic fixtures (rather than searching for security exploits).

---

## Live Assessment Matrix

| Target | Category | License | Commit | Mode | Offline? | Score | Dossier |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [Adeu (DOCX Virtual DOM & Redlining MCP)](https://github.com/dealfluence/adeu) | `docx-redlining` | `MIT` | `7446d28` | `uv-ephemeral-sandbox` | Yes | **98.5** (`PASS`) | [Report](reports/adeu.md) |
| [Eyecite (Free Law Project Citation Parser)](https://github.com/freelawproject/eyecite) | `legal-nlp-citations` | `BSD-2-Clause` | `5785fca` | `uv-ephemeral-sandbox` | Yes | **98.2** (`PASS`) | [Report](reports/eyecite.md) |
| [Anthropic Knowledge Work Legal Plugin](https://github.com/anthropics/knowledge-work-plugins) | `agent-skills-playbooks` | `Apache-2.0` | `7c79abd` | `static-ephemeral-sandbox` | Yes | **97.2** (`PASS`) | [Report](reports/claude-legal-plugin.md) |
| [Redlines (Legal Inline Diff Library)](https://github.com/houfu/redlines) | `docx-redlining` | `MIT` | `e3b8e01` | `uv-ephemeral-sandbox` | Yes | **97.2** (`PASS`) | [Report](reports/redlines.md) |
| [CourtListener + eCFR MCP Server (Vaquill-AI)](https://github.com/Vaquill-AI/courtlistener-mcp) | `mcp-servers` | `MIT` | `9078d09` | `uv-ephemeral-sandbox` | Yes | **96.2** (`PASS`) | [Report](reports/courtlistener-mcp.md) |
| [Legal MCP Server (agentic-ops/legal-mcp)](https://github.com/agentic-ops/legal-mcp) | `mcp-servers` | `AGPL-3.0` | `e726301` | `uv-ephemeral-sandbox` | No | **19.5** (`FAIL`) | [Report](reports/legal-mcp.md) |

---

## 4-Stage Assessment Pipeline

1. **Provision & Cold Start (20%):** Clones repository HEAD in a clean sandbox (`docker-isolated` when Docker daemon is active, otherwise `uv-ephemeral-sandbox`), builds dependencies, and times startup.
2. **Surface & Protocol Discovery (15%):** Introspects CLI entrypoints, Python modules, plugin manifests, or executes a live JSON-RPC 2.0 `stdio` MCP handshake (`initialize` -> `tools/list` -> `resources/list` -> `prompts/list`).
3. **Synthetic Legal Fixture Probes (40%):** Executes deterministic assertions against [`assessor/fixtures/`](../assessor/fixtures/) (`saas_msa_v1_clean.docx`, `saas_msa_v2_counterparty.docx`, `sample_brief_citations.txt`, `playbook_rules.json`) including OOXML `w:ins`/`w:del` XML integrity verification.
4. **Confidentiality & Attorney Ergonomics (15% + 10%):** Verifies air-gapped offline execution (`HTTP_PROXY`/`HTTPS_PROXY` blackholed, API keys cleared, or `--network none` in Docker) plus license clarity and auditability.

## Re-Running Assessments Locally

```bash
# 1. Rebuild synthetic DOCX/brief/playbook fixtures
python3 -m assessor build-fixtures

# 2. List configured targets
python3 -m assessor list

# 3. Assess a single target or all targets and re-render dossiers
python3 -m assessor run adeu
python3 -m assessor run --all
python3 -m assessor render-index
```
