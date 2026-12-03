# Capability Dossier: Redlines (Legal Inline Diff Library)

* **Repository:** [https://github.com/houfu/redlines](https://github.com/houfu/redlines)
* **Category:** `docx-redlining` · **Probe Type:** `text_redline`
* **License:** `MIT`
* **Assessed At (UTC):** `2026-12-02T05:00:50Z`
* **Target Commit SHA:** `e3b8e01795553ba47c80b2accba7835a3a1cd45e`
* **Execution Sandbox:** `host-venv (not isolated)`
* **Result:** `PASS` · assertions passed: **4/4** · smoke-test score: 99.0/100
* **Scoring note:** only measured dimensions count; unmeasured ones are shown as `not measured`. This is a smoke test on a few synthetic fixtures, not an accuracy benchmark.
* **Ran Without Network Access (best effort, proxy-blocked):** `YES`
* **Cold Start / Probe Duration:** `1.66s` / `0.6s`

---

## Dimension Scorecard

| Dimension | Weight | Score |
| :--- | :---: | :---: |
| Reproducibility & Cold Start | 20% | 100.0 |
| Interface & Protocol Surface | 15% | 95.0 |
| Functional Checks (fraction of assertions passed) | 40% | 100.0 |
| Confidentiality & Offline Posture | 15% | not measured |
| Attorney Ergonomics & Provenance | 10% | not measured |

## Key Empirical Findings

* Provisioned `redlines` in 1.66s at commit `e3b8e01795`.
* Produces accurate inline HTML/Markdown/JSON diffs for clause comparison UIs, though unlike `adeu`, it targets text/Markdown rather than native OOXML `.docx` Track Changes.

## Probe Assertions

| Assertion | Result | Empirical Detail |
| :--- | :---: | :--- |
| `inline_redline_markers_generated` | **PASS** | Generated inline deletion and insertion markup on Liability clause delta |
| `clause_substance_preserved` | **PASS** | Preserved deleted 12-month cap and inserted 1-month cap in diff output |
| `machine_readable_json_diff` | **PASS** | Emitted structured `output_json` diff payload for downstream agent consumption |
| `cli_entrypoint_smoke_test` | **PASS** | Verified `redlines --help` CLI entrypoint offline |

## Discovered Surface & Telemetry

```json
{
  "sample_diff": {
    "markdown": "NEITHER PARTY SHALL BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES. <span style='color:red;font-weight:700;text-decoration:line-through;'>EXCEPT FOR BREACH OF SECTION 2 (CONFIDENTIALITY) OR SECTION 4 (INDEMNIFICATION), </span>EACH PARTY'S AGGREGATE LIABILITY UNDER THIS AGREEMENT SHALL NOT EXCEED THE FEES PAID BY CUSTOMER IN THE <span style='color:red;font-weight:700;text-decoration:line-through;'>TWELVE (12) MONTHS </span><span style='color:green;font-weight:700;'>ONE (1) MONTH </span>PRECEDING THE CLAIM.",
    "json": [
      {
        "source": "EXCEPT FOR BREACH OF SECTION 2 (CONFIDENTIALITY) OR SECTION 4 (INDEMNIFICATION), ",
        "test": null
      },
      {
        "source": "TWELVE (12) MONTHS ",
        "test": "ONE (1) MONTH "
      }
    ],
    "has_del_tag": true,
    "has_ins_tag": true
  },
  "cli_available": true
}
```

_Raw JSON artifact: [`assessments/results/redlines.json`](../results/redlines.json)_
