# Public Legal Data APIs, Open Corpora & Evaluation Benchmarks

Building trustworthy legal agents requires **grounded primary law sources** (to eliminate fabricated citations) and **standardized legal benchmarks** (to measure accuracy before deploying to attorneys).

---

## 1. Public Legal Data APIs & Downloads

| Source | Documentation & Downloads | Access & Reuse | Ideal Agent / MCP Use Case |
| :--- | :--- | :--- | :--- |
| **CourtListener REST API v4** (Free Law Project) | [API overview](https://wiki.free.law/c/courtlistener/help/api) · [REST v4 docs](https://wiki.free.law/c/courtlistener/help/api/rest/v4/rest-api-v47) · [Free Law Project](https://free.law/) | Use an account token with the `Token` authorization scheme. Rate limits apply. | Grounded case-law search, RECAP/PACER federal dockets, judge profiles, citation validation |
| **CourtListener case-law bulk data** | [Bulk data docs](https://wiki.free.law/c/courtlistener/help/api/bulk-data/bulk-legal-data) · [Download index](https://com-courtlistener-storage.s3-us-west-2.amazonaws.com/list.html?prefix=bulk-data/) | Public CSV snapshots refreshed quarterly. Free Law Project reports no known copyright restrictions on the bulk files. | Build a local index of opinion text, case metadata, and citations between opinions. |
| **Electronic Code of Federal Regulations (eCFR)** | [`/api/versioner/v1/titles.json`](https://www.ecfr.gov/api/versioner/v1/titles.json) | No API key required; public read-only JSON/XML | Point-in-time federal regulation retrieval and CFR section structure resolution |
| **GovInfo API** (U.S. GPO) | [GovInfo OpenAPI Docs](https://api.govinfo.gov/docs/) | Free `api.data.gov` API key (`?api_key=...`) | Congressional bills, U.S. Code, Federal Register, and federal court opinions |
| **GovInfo U.S. Courts Opinions (USCOURTS)** | [Browse the collection](https://www.govinfo.gov/app/collection/uscourts) · [Coverage and search guide](https://www.govinfo.gov/help/uscourts) | Public PDF downloads. See [GovInfo's copyright notice](https://www.govinfo.gov/about/policies). | Retrieve official opinions from selected federal appellate, district, bankruptcy, and other national courts, generally from 2004 onward. Coverage varies by court. |
| **SEC EDGAR Developer APIs** | [SEC EDGAR API Docs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | No API key; **must** pass descriptive `User-Agent` header (`FirmName contact@domain.com`) | M&A/securities diligence, material contract (Exhibit 10) lookup, XBRL financial data |
| **U.S. Code bulk downloads (OLRC)** | [Current release](https://uscode.house.gov/download.html) · [Prior releases](https://uscode.house.gov/priorreleasepoints.html) | Public USLM XML, XHTML, and PDF downloads. | Pin a Code release for reproducible section retrieval and citation tests. |
| **U.S. Reports (Supreme Court of the United States)** | [Bound volumes and preliminary prints](https://www.supremecourt.gov/opinions/USReports.aspx) | Public PDF downloads. | Verify quotations and pin cites against official Supreme Court reporter pagination. |
| **U.S. Supreme Court slip opinions** | [Current-term opinions](https://www.supremecourt.gov/opinions/slipopinion) · [Publication process](https://www.supremecourt.gov/opinions/opinions.aspx) | Public PDF downloads. The Court may revise an opinion during publication. | Retrieve decisions when issued and check official pagination when the Court publishes a paginated version. |
| **California Legislative Information bulk data** | [Download index](https://downloads.leginfo.legislature.ca.gov/) · [Table documentation (PDF)](https://downloads.leginfo.legislature.ca.gov/pubinfo_Readme.pdf) | Public ZIP archives with tab-delimited files and a SQL schema. | Build a local index of California code sections, bill versions, votes, and bill histories. |
| **New York State Senate Open Legislation API** | [API documentation](https://legislation.nysenate.gov/static/docs/html/index.html) | Free API key. See the [site's reuse notice](https://legislation.nysenate.gov/). | Retrieve New York bills, votes, and law sections. The laws API supports historical lookup by published date. |
| **EU Publications Office Cellar** | [Data access documentation](https://op.europa.eu/en/web/cellar/cellar-data) | Public REST downloads and SPARQL metadata queries. See the [EUR-Lex reuse notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html?locale=en). | Retrieve multilingual legal acts, Official Journal documents, and EU case law by stable identifier. |
| **Japan e-Gov Law API v2** | [OpenAPI documentation](https://laws.e-gov.go.jp/api/2/swagger-ui/index.html) · [Bulk XML](https://laws.e-gov.go.jp/bulkdownload) | Public access under [e-Gov's reuse terms](https://laws.e-gov.go.jp/terms). The full-text JSON format is experimental. | Retrieve Japanese laws and regulations by date, with historical coverage from April 2017. |

### U.S. case-law coverage

Free Law Project reports that CourtListener covers more than 99.9% of published U.S. precedential case law. Coverage of unpublished decisions, trial-court orders, and docket filings varies. For an empty result, report “No match in the sources searched” and record the courts and date range searched. [Coverage statement](https://wiki.free.law/c/courtlistener/help/data-coverage/case-law) · [Known gaps](https://wiki.free.law/c/courtlistener/help/search/i-cant-find-something-when-i-search-courtlistener-help) · [Court directory](https://www.courtlistener.com/help/api/jurisdictions/)

---

## 2. Open Legal Benchmarks & Pretraining/Eval Datasets

| Benchmark / Dataset | Repository / Report | Coverage & Evaluation Focus |
| :--- | :--- | :--- |
| **LegalBench** | [`HazyResearch/legalbench`](https://github.com/HazyResearch/legalbench) (662 stars) | 162 collaborative legal reasoning tasks across issue-spotting, rule-recall, rule-application, interpretation, and rhetorical understanding |
| **CUAD** (Contract Understanding Atticus Dataset) | [`The-Atticus-Project/cuad`](https://github.com/The-Atticus-Project/cuad) (579 stars) | 500+ commercial contracts annotated across 41 clause categories (change of control, uncapped liability, exclusivity, non-compete, etc.) |
| **ContractNLI** | [Project Site](https://stanfordnlp.github.io/contract-nli/) · [`stanfordnlp/contract-nli`](https://github.com/stanfordnlp/contract-nli) | Document-level natural language inference over NDAs—entailment/contradiction/not-mentioned classification with span evidence |
| **Pile of Law** | [`Breakend/PileOfLaw`](https://github.com/Breakend/PileOfLaw) (151 stars) | ~256GB open corpus of U.S. court opinions, SEC filings, contracts, statutes, and administrative rules with legal-norm filtering |
| **LegalBench-RAG** | [Code and data](https://github.com/zeroentropy-ai/legalbenchrag) · [Paper](https://arxiv.org/abs/2408.10343) | Score retrieval precision and recall against character-level reference spans for 6,858 queries. The code is MIT-licensed. The corpus draws on four datasets with their own terms. |
| **ACORD (Atticus Clause Retrieval Dataset)** | [Project](https://www.atticusprojectai.org/acord/) · [Dataset](https://huggingface.co/datasets/theatticusproject/acord) | Evaluate contract clause ranking for 114 drafting queries using over 126,000 attorney-rated query–clause pairs. The dataset is CC BY 4.0. |
| **LePhantomCite** | [Project](https://princeton-polaris-lab.github.io/legal-hallucination-webpage/) · [Dataset](https://huggingface.co/datasets/ai-law-society-lab/Legal_Phantom_Citation) | Test whether citation checkers catch errors such as invented citations, incorrect pin cites, and misquotes across 1,300 examples. The dataset card lists CC BY 4.0. |
| **Vals AI — VLAIR** | [Vals Legal AI Report (VLAIR)](https://www.vals.ai/industry-reports/vlair-2-27-25) | Independent empirical benchmark comparing legal AI products and frontier models against human attorneys across Q&A, redlining, chronology, and extraction |
| **Vals AI — LegalBench Leaderboard** | [Vals LegalBench](https://www.vals.ai/benchmarks/legal_bench) | Live accuracy/cost/latency tracking across frontier and open-weight models on LegalBench tasks |

---

## 3. Recommended Evaluation Stack for Builder-Attorneys

1. **Deterministic Unit Tests First:** Before calling any LLM, unit-test your `.docx` OpenXML patcher (`w:ins`/`w:del` round-trips), your `eyecite` citation parser, and your deterministic knockout rules (e.g., governing law or liability cap overrides).
2. **Playbook Golden Set:** Maintain 15–30 synthetic or anonymized counterparty contracts with known planted deviations (like the fixture suite in [`assessor/fixtures/`](../assessor/fixtures/)).
3. **Track Latency vs. Precision:** Follow Harvey's benchmarking practice—measure both **risk-classification F1** and **minimal-edit adherence** whenever swapping prompts, chunkers, or base models.

## 4. Contract Templates for Test Fixtures

- **Common Paper Standard Contracts** publishes versioned cloud service agreements, mutual NDAs, and data processing agreements under CC BY 4.0. Download a template to work locally and create attributed variants with known edits for clause extraction and DOCX redlining tests. [Common Paper Standard Contracts](https://commonpaper.com/standards)
