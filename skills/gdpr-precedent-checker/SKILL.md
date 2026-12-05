---
name: gdpr-precedent-checker
description: Check whether a proposed or actual company activity could violate the GDPR based on prior DPA/court enforcement actions and empirical fine distributions. Use whenever an attorney, DPO, or compliance engineer asks to evaluate a business practice, product feature, data breach, or marketing/AI workflow against GDPR enforcement precedent.
---

# GDPR Precedent & Penalty Risk Checker

Use this skill when evaluating a corporate activity, product feature, or incident against **actual European Data Protection Authority (DPA) and court enforcement precedent** stored locally in `data/gdpr/`.

> [!NOTE]
> This workflow supports structured legal risk assessment using public enforcement records. It is not formal legal advice; always verify specific statutory exemptions, national implementing laws (e.g., Art. 88 employment rules, ePrivacy Directive cookie rules), and current EDPB guidance.

---

## Step 1: Decompose the Company Activity into Structured Legal Facets

Before running any search, break the user's scenario into:
1. **Core Processing Activity / Conduct:** (e.g., scraping public profiles for AI training, dropping non-essential analytics cookies, sending promotional SMS without opt-in, transferring HR data to a US vendor, suffering ransomware on an unencrypted server).
2. **Data Categories & Subjects:** Ordinary personal data vs. Art. 9 special categories (health, biometrics, facial templates) vs. Art. 8 minors' data vs. employee/HR data.
3. **Lawful Basis & Governance Signals:** Presence or absence of consent, legitimate interest assessment (LIA), Art. 13/14 privacy notice, Art. 28 DPA, Art. 35 DPIA, or Chapter V transfer safeguards (SCCs/adequacy).
4. **Target Jurisdiction / Sector:** Lead supervisory authority or EEA member state (if known) and industry sector.

---

## Step 2: Query the Local Enforcement Corpus (100% Offline)

Ensure the local SQLite FTS5 index is built from the saved JSONL snapshots, then run the hybrid matcher (`gdpr check`) and article lookup (`gdpr article`):

```bash
# Run multi-channel hybrid precedent check (Conduct Tags + GDPR Articles + BM25 + Full-Cohort Stats)
.venv/bin/python -m gdpr check "<concise description of company activity>" --top 10 --json

# Optional: filter by country or sector
.venv/bin/python -m gdpr check "<activity>" --country "France" --json

# Inspect all enforcement decisions and fine percentiles for a specific GDPR article
.venv/bin/python -m gdpr article "Art. 32" --top 10 --json

# Retrieve full details for a cited ETid
.venv/bin/python -m gdpr case ETid-1900
```

If an MCP client is wired to [`gdpr/mcp_server.py`](../../gdpr/mcp_server.py), call `check_gdpr_fact_pattern`, `lookup_gdpr_article`, and `get_gdpr_case` instead of shelling out.

---

## Step 3: Perform Element-by-Element Fact Comparison (Do Not Rely on Similarity Scores Alone)

After inspecting the JSON output:
1. **Check the Full Precedent Cohort (`cohort_statistics`):** Report the total number of matching enforcement decisions (`cohort_size`), how many resulted in monetary fines (`fined_count`), and the empirical **median, 75th-percentile, and maximum EUR fines** across the entire cohort—not just the top 10 returned examples.
2. **Contrast Matching vs. Distinguishing Facts:** For the top 3–5 analogous `ETid` cases (and any `gdprhub_deep_cases` Facts/Holdings):
   - Explain **what aligns** (e.g., indirect collection without Art. 14 notice, lack of Art. 6(1) basis, unencrypted storage).
   - Explain **what distinguishes** the client's activity (scale of affected data subjects, commercial monetization vs. internal research, proactive DPIA/opt-out controls, or national ePrivacy overlap).
3. **Evaluate Art. 83(2) Aggravating & Mitigating Factors:** Walk through `distinguishing_checklist` (gravity/duration, intent vs. negligence, cooperation, prior violations, sensitive data).

---

## Step 4: Output Format for Attorneys & Product Counsel

Deliver a concise, citation-backed **GDPR Enforcement Precedent Memo**:
1. **Bottom-Line Risk Posture & Triggered Articles** (with `LOW` / `MEDIUM` / `HIGH` / `CRITICAL` risk tier).
2. **Empirical Cohort Penalty Benchmark** (`cohort_size`, `fined_count`, median / p75 / max fine in EUR, most frequently co-cited articles).
3. **Key Analogous Enforcement Precedents** (table with `ETid`, Date, Country/DPA, Fine EUR, Violated Articles, and Analogous/Distinguishing rationale).
4. **Actionable Engineering & Legal Mitigations** (concrete changes that move the activity out of the fined precedent pattern—e.g., Art. 14 notice timing, true opt-in consent, encryption-at-rest, Art. 28 DPA, DPIA).
