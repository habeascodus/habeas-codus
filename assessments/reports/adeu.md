# Capability Dossier: Adeu (DOCX Virtual DOM & Redlining MCP)

* **Repository:** [https://github.com/dealfluence/adeu](https://github.com/dealfluence/adeu)
* **Category:** `docx-redlining` · **Probe Type:** `docx_redline`
* **License:** `MIT`
* **Assessed At (UTC):** `2026-12-02T05:03:33Z`
* **Target Commit SHA:** `7446d28ab28d4b6ae3ebdfbd264625d8e779305f`
* **Execution Sandbox:** `uv-ephemeral-sandbox`
* **Overall Capability Score:** **98.5 / 100** (`PASS`)
* **Offline / Air-Gapped Execution Verified:** `YES`
* **Cold Start / Probe Duration:** `2.37s` / `4.75s`

---

## Dimension Scorecard

| Dimension | Weight | Score |
| :--- | :---: | :---: |
| Reproducibility & Cold Start | 20% | 100.0 |
| Interface & Protocol Surface | 15% | 100.0 |
| Functional Capability & Accuracy | 40% | 100.0 |
| Confidentiality & Offline Posture | 15% | 100.0 |
| Attorney Ergonomics & Provenance | 10% | 85.0 |

## Key Empirical Findings

* Provisioned `adeu[mcp]` in 2.37s at commit `7446d28ab2`.
* Live MCP stdio handshake exposed 7 tools and read synthetic `.docx` offline.
* Native Word Track Changes verified in OOXML (`w:ins`=2, `w:del`=2, margin comments=0).

## Probe Assertions

| Assertion | Result | Empirical Detail |
| :--- | :---: | :--- |
| `cli_extract_counterparty_docx` | **PASS** | Extracted counterparty MSA text offline via `adeu extract` |
| `cli_diff_detects_contract_deltas` | **PASS** | Detected planted counterparty deltas between v1 and v2 MSAs |
| `mcp_stdio_handshake_and_tools_list` | **PASS** | Discovered 7 MCP tools: accept_all_changes, apply_text_revision, diff_docx_files, open_local_file, process_document_batch, read_docx, sanitize_docx |
| `mcp_read_docx_offline` | **PASS** | Live MCP `read_docx` tool read counterparty .docx with network blocked |
| `native_ooxml_track_changes_roundtrip` | **PASS** | Verified valid OOXML with w:ins=2, w:del=2, comments=0 |

## Discovered Surface & Telemetry

```json
{
  "mcp_tools": [
    "accept_all_changes",
    "apply_text_revision",
    "diff_docx_files",
    "open_local_file",
    "process_document_batch",
    "read_docx",
    "sanitize_docx"
  ],
  "server_info": {
    "name": "Adeu Redlining Service",
    "version": "4.2.1"
  },
  "ooxml_validation": {
    "valid_zip": true,
    "valid_xml": true,
    "w_ins_count": 2,
    "w_del_count": 2,
    "has_comments_xml": false,
    "comment_count": 0
  }
}
```

_Raw JSON artifact: [`assessments/results/adeu.json`](../results/adeu.json)_
