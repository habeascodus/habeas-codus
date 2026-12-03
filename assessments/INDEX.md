# Legal AI Capability Assessments (`assessor/`)

The assessor installs open-source legal AI projects in a throwaway virtualenv and runs small deterministic checks against synthetic fixtures. It is a **smoke test**: it shows whether a project installs, starts, and handles a few known inputs. It does **not** measure accuracy on real matters, and it is **not** a security sandbox (see the warning below).

> [!WARNING]
> Targets are cloned at HEAD and pip-installed on your machine, so their code runs with your user privileges. Run the assessor inside a disposable VM or container. Network blocking is best-effort proxy blackholing, so a pass means the probe did not need the network, not that the target is air-gapped.

---

## Live Assessment Matrix

| Target | Category | License | Commit | Mode | Checks Passed | Result | Dossier |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [Adeu (DOCX Virtual DOM & Redlining MCP)](https://github.com/dealfluence/adeu) | `docx-redlining` | `MIT` | `7446d28` | `host-venv (not isolated)` | 5/5 | `PASS` | [Report](reports/adeu.md) |
| [CourtListener + eCFR MCP Server (Vaquill-AI)](https://github.com/Vaquill-AI/courtlistener-mcp) | `mcp-servers` | `MIT` | `9078d09` | `host-venv (not isolated)` | 4/4 | `PASS` | [Report](reports/courtlistener-mcp.md) |
| [Eyecite (Free Law Project Citation Parser)](https://github.com/freelawproject/eyecite) | `legal-nlp-citations` | `BSD-2-Clause` | `5785fca` | `host-venv (not isolated)` | 4/4 | `PASS` | [Report](reports/eyecite.md) |
| [Redlines (Legal Inline Diff Library)](https://github.com/houfu/redlines) | `docx-redlining` | `MIT` | `e3b8e01` | `host-venv (not isolated)` | 4/4 | `PASS` | [Report](reports/redlines.md) |
| [Legal MCP Server (agentic-ops/legal-mcp)](https://github.com/agentic-ops/legal-mcp) | `mcp-servers` | `AGPL-3.0` | `e726301` | `host-venv (not isolated)` | 0/4 | `FAIL` | [Report](reports/legal-mcp.md) |
| [Anthropic Knowledge Work Legal Plugin](https://github.com/anthropics/knowledge-work-plugins) | `agent-skills-playbooks` | `Apache-2.0` | `7c79abd` | `static-read-only (no install, no execution)` | 4/4 | `STATIC` | [Report](reports/claude-legal-plugin.md) |

---

## 4-Stage Assessment Pipeline

1. **Provision & Cold Start (20%):** Clones repository HEAD, builds dependencies in a throwaway host virtualenv, and times startup. Failure to install or start scores 0.
2. **Surface Discovery (15%, where measured):** Runs a live JSON-RPC 2.0 `stdio` MCP handshake (`initialize` -> `tools/list` -> `resources/list` -> `prompts/list`) or a CLI smoke test.
3. **Synthetic Fixture Checks (40%):** A handful of deterministic assertions against [`assessor/fixtures/`](../assessor/fixtures/), such as OOXML `w:ins`/`w:del` integrity or citation extraction on a short brief. Results are reported as assertions passed out of total; with so few assertions a numeric score is not meaningful.
4. **Not scored:** Confidentiality, attorney ergonomics, and real-world accuracy are not measured. Dimensions a probe does not measure show `not measured` and are excluded from the score. Skill packs get a static structure check only (`STATIC`, no score).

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
