# Public Legal Data APIs, Open Corpora & Evaluation Benchmarks

Building trustworthy legal agents requires **grounded primary law sources** (to eliminate fabricated citations) and **standardized legal benchmarks** (to measure accuracy before deploying to attorneys).

---

## 1. Free & Public Primary-Law APIs

| Source | Endpoint / Docs | Authentication & Fair-Use Notes | Ideal Agent / MCP Use Case |
| :--- | :--- | :--- | :--- |
| **CourtListener REST API v4** (Free Law Project) | [API Wiki](https://wiki.free.law/c/courtlistener/help/api) · [Free Law Project](https://free.law/) | Free account + Bearer token; generous research rate limits | Grounded case-law search, RECAP/PACER federal dockets, judge profiles, citation validation |
| **Electronic Code of Federal Regulations (eCFR)** | [`/api/versioner/v1/titles.json`](https://www.ecfr.gov/api/versioner/v1/titles.json) | No API key required; public read-only JSON/XML | Point-in-time federal regulation retrieval and CFR section structure resolution |
| **GovInfo API** (U.S. GPO) | [GovInfo OpenAPI Docs](https://api.govinfo.gov/docs/) | Free `api.data.gov` API key (`?api_key=...`) | Congressional bills, U.S. Code, Federal Register, and federal court opinions |
| **SEC EDGAR Developer APIs** | [SEC EDGAR API Docs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | No API key; **must** pass descriptive `User-Agent` header (`FirmName contact@domain.com`) | M&A/securities diligence, material contract (Exhibit 10) lookup, XBRL financial data |

---

## 2. Open Legal Benchmarks & Pretraining/Eval Datasets

| Benchmark / Dataset | Repository / Report | Coverage & Evaluation Focus |
| :--- | :--- | :--- |
| **LegalBench** | [`HazyResearch/legalbench`](https://github.com/HazyResearch/legalbench) (662 stars) | 162 collaborative legal reasoning tasks across issue-spotting, rule-recall, rule-application, interpretation, and rhetorical understanding |
| **CUAD** (Contract Understanding Atticus Dataset) | [`The-Atticus-Project/cuad`](https://github.com/The-Atticus-Project/cuad) (579 stars) | 500+ commercial contracts annotated across 41 clause categories (change of control, uncapped liability, exclusivity, non-compete, etc.) |
| **ContractNLI** | [Project Site](https://stanfordnlp.github.io/contract-nli/) · [`stanfordnlp/contract-nli`](https://github.com/stanfordnlp/contract-nli) | Document-level natural language inference over NDAs—entailment/contradiction/not-mentioned classification with span evidence |
| **Pile of Law** | [`Breakend/PileOfLaw`](https://github.com/Breakend/PileOfLaw) (151 stars) | ~256GB open corpus of U.S. court opinions, SEC filings, contracts, statutes, and administrative rules with legal-norm filtering |
| **Vals AI — VLAIR** | [Vals Legal AI Report (VLAIR)](https://www.vals.ai/industry-reports/vlair-2-27-25) | Independent empirical benchmark comparing legal AI products and frontier models against human attorneys across Q&A, redlining, chronology, and extraction |
| **Vals AI — LegalBench Leaderboard** | [Vals LegalBench](https://www.vals.ai/benchmarks/legal_bench) | Live accuracy/cost/latency tracking across frontier and open-weight models on LegalBench tasks |

---

## 3. Recommended Evaluation Stack for Builder-Attorneys

1. **Deterministic Unit Tests First:** Before calling any LLM, unit-test your `.docx` OpenXML patcher (`w:ins`/`w:del` round-trips), your `eyecite` citation parser, and your deterministic knockout rules (e.g., governing law or liability cap overrides).
2. **Playbook Golden Set:** Maintain 15–30 synthetic or anonymized counterparty contracts with known planted deviations (like the fixture suite in [`assessor/fixtures/`](../assessor/fixtures/)).
3. **Track Latency vs. Precision:** Follow Harvey's benchmarking practice—measure both **risk-classification F1** and **minimal-edit adherence** whenever swapping prompts, chunkers, or base models.
