# Capability Dossier: Eyecite (Free Law Project Citation Parser)

* **Repository:** [https://github.com/freelawproject/eyecite](https://github.com/freelawproject/eyecite)
* **Category:** `legal-nlp-citations` · **Probe Type:** `citations`
* **License:** `BSD-2-Clause`
* **Assessed At (UTC):** `2026-12-02T04:59:46Z`
* **Target Commit SHA:** `5785fca804c29f521514c658d4f7295c24fd31ba`
* **Execution Sandbox:** `host-venv (not isolated)`
* **Result:** `PASS` · assertions passed: **4/4** · smoke-test score: 100.0/100
* **Scoring note:** only measured dimensions count; unmeasured ones are shown as `not measured`. This is a smoke test on a few synthetic fixtures, not an accuracy benchmark.
* **Ran Without Network Access (best effort, proxy-blocked):** `YES`
* **Cold Start / Probe Duration:** `2.75s` / `0.95s`

---

## Dimension Scorecard

| Dimension | Weight | Score |
| :--- | :---: | :---: |
| Reproducibility & Cold Start | 20% | 100.0 |
| Interface & Protocol Surface | 15% | not measured |
| Functional Checks (fraction of assertions passed) | 40% | 100.0 |
| Confidentiality & Offline Posture | 15% | not measured |
| Attorney Ergonomics & Provenance | 10% | not measured |

## Key Empirical Findings

* Provisioned `eyecite` in 2.75s at commit `5785fca804`.
* Extracted 9 total citations with 100% recall on U.S. Reports, federal statutes/CFR, and antecedent resolution for `Id.` and `supra`.

## Probe Assertions

| Assertion | Result | Empirical Detail |
| :--- | :---: | :--- |
| `full_case_citation_recall` | **PASS** | Extracted 4 full case citations: ['365 U.S. 167', '436 U.S. 658', '550 U.S. 544', '556 U.S. 662'] |
| `statutory_and_cfr_extraction` | **PASS** | Extracted statutory/regulatory citations: ['42 U.S.C. § 1983', '17 C.F.R. § 240'] |
| `id_and_supra_antecedent_resolution` | **PASS** | `Id.` resolved to ['556 U.S. 662'] and `supra` resolved to ['550 U.S. 544'] |
| `decoy_false_positive_rejection` | **PASS** | Rejected all 4 synthetic decoys (v2.4.1, 2026-10-08, $125,000.00, Section 8.2(a)) |

## Discovered Surface & Telemetry

```json
{
  "citation_extraction": {
    "total_citations": 9,
    "matched_texts": [
      "556 U.S. 662",
      "550 U.S. 544",
      "556 U.S. at 678",
      "Id.",
      "42 U.S.C. \u00a7 1983",
      "365 U.S. 167",
      "436 U.S. 658",
      "supra,",
      "17 C.F.R. \u00a7 240"
    ],
    "full_cases": [
      "556 U.S. 662",
      "550 U.S. 544",
      "365 U.S. 167",
      "436 U.S. 658"
    ],
    "full_laws": [
      "42 U.S.C. \u00a7 1983",
      "17 C.F.R. \u00a7 240"
    ],
    "id_count": 1,
    "supra_count": 1,
    "resolved_id_targets": [
      "556 U.S. 662"
    ],
    "resolved_supra_targets": [
      "550 U.S. 544"
    ]
  }
}
```

_Raw JSON artifact: [`assessments/results/eyecite.json`](../results/eyecite.json)_
