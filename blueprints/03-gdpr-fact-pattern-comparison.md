# Blueprint 03: Mitigating Vector & Chunking Shortcomings in Legal Fact-Pattern Comparison

When attorneys ask an AI system *"Does our client's proposed activity violate the GDPR based on prior enforcement?"*, naive **chunked vector RAG** (embedding 500-token chunks and fetching top-5 cosine neighbors) systematically misfires. This blueprint explains **why** pure vector retrieval fails for precedent comparison and documents the **4-layer hybrid architecture** implemented in [`gdpr/`](../gdpr/).

---

## 1. Five Ways Naive Chunked Vector RAG Fails on Legal Fact Patterns

| Failure Mode | What Goes Wrong in Naive Vector RAG | Concrete Legal Consequence |
| :--- | :--- | :--- |
| **1. Chunk-Boundary Amnesia** | Splitting a 20-page DPA ruling into 500-token chunks separates the *Facts* (e.g., "scraped public LinkedIn profiles") from the *Holding & Penalty* ("EUR 30M fine under Art. 5(1)(a), 6, 14") on page 18. | A retrieved chunk matches the topic semantically without carrying the dispositive outcome, or attributes a penalty from one count to facts from another. |
| **2. Top-K Cutoff Blindness** | Embedding search returns only `k=5` or `k=10` nearest neighbors. In GDPR enforcement, 300+ past cases may match a single conduct pattern (e.g., Art. 32 ransomware breaches). | Returning only the 5 highest-scoring chunks hides the true enforcement distribution (e.g., whether median fines are EUR 5,000 or EUR 500,000, or how often warnings replace fines). |
| **3. Lexical & Topic Bleed** | Dense embeddings map "employee", "email", and "consent" close together whether the case is about *workplace email monitoring*, *CC-vs-BCC leaks*, or *unsolicited customer newsletters*. | Cosine similarity retrieves superficially similar vocabulary from the wrong legal doctrine (Art. 88 HR vs. Art. 21 direct marketing). |
| **4. Negation & Exception Blindness** | Embedding models poorly distinguish *"collected biometric data **with** explicit Art. 9(2)(a) consent"* from *"collected biometric data **without** consent"*, or *"notified DPA within 72 hours"* vs. *"failed to notify"*. | An exonerating compliance control can retrieve as a violation precedent (or vice versa). |
| **5. Authority & Temporal Flattening** | Pure semantic similarity treats a 2018 EUR 300 municipal warning as equally relevant to a 2025 EDPB-coordinated EUR 20M AI decision. | Counsel receives outdated or non-representative precedents without jurisdiction/recency context. |

---

## 2. The 4-Layer Mitigation Architecture (Implemented in [`gdpr/`](../gdpr/))

```mermaid
flowchart TD
    Q["User Fact Pattern (e.g., AI Scraping / Unencrypted Breach / AdTech)"] --> A["Layer 1: Structured Legal Facet Decomposition"]
    A -->|"Conduct Tags (14 patterns)"| C1["Channel 1: Exact Conduct Facet Match"]
    A -->|"Normalized GDPR Articles"| C2["Channel 2: Article Hierarchy Match (Art. 5(1)(a) -> Art. 5)"]
    A -->|"Sanitized Keywords"| C3["Channel 3: Whole-Case BM25 FTS5 (Zero Mid-Case Chunking)"]
    C1 --> RRF["Layer 2: Reciprocal Rank Fusion (RRF) + Authority/Fine Signals"]
    C2 --> RRF
    C3 --> RRF
    A -->|"Full Cohort Scope"| STAT["Layer 3: Full-Cohort Empirical Penalty Aggregation (Median, P75, Max EUR)"]
    RRF --> RERANK["Layer 4: Element-by-Element Fact Comparison + Art. 83(2) Checklist"]
    STAT --> RERANK
    GH["GDPRhub Detailed Facts & Holdings"] --> RERANK
```

### Mitigation 1: Whole-Case Parent-Document Indexing + Structured Facets (Fixing Chunk Boundaries)
* **Never embed raw decision text blindly as isolated chunks.** Keep each enforcement decision as an atomic parent record (`ETid`) paired with normalized metadata: exact + parent GDPR articles (`Art. 5(1)(a)` + `Art. 5`), DPA/country, fine amount, and structured **conduct tags** (`ai_profiling_scraping`, `data_breach_inadequate_security`, `dsar_rights_failure`, etc.).
* When indexing long full-text rulings (like GDPRhub pages), store **section-typed fields** (`facts` vs. `holding`) separately rather than sliding-window token chunks, or use parent-document retrieval so the retriever always returns the full case metadata alongside any matched passage.

### Mitigation 2: Multi-Channel Hybrid Recall with Reciprocal Rank Fusion (RRF)
* Instead of relying on one fragile vector score, combine three complementary retrieval channels in [`gdpr/matcher.py`](../gdpr/matcher.py):
  1. **Structured Conduct-Pattern Channel:** Maps the user's activity against 14 curated GDPR conduct taxonomies (`gdpr/taxonomy.py`).
  2. **Normalized Article Hierarchy Channel:** Matches both exact sub-articles and parent articles.
  3. **Whole-Case BM25 (`SQLite FTS5`):** Captures exact legal terms, product names, and technical mechanisms (`ransomware`, `bcc`, `cookie wall`, `facial recognition`) that dense embeddings blur.
* Combine the top-200 candidates from each channel via **Reciprocal Rank Fusion** ($\sum w_i / (60 + \text{rank}_i)$) so a case corroborated across conduct tags, articles, and keywords outranks accidental lexical hits.

### Mitigation 3: Full-Cohort Statistical Aggregation (Fixing Top-K Cutoffs)
* **Separate "representative examples" from "statistical exposure."** Even if you only show an attorney the top 10 precedent cases, compute `cohort_size`, `fined_count`, and `min / median / p75 / max` EUR fine distributions across the **entire matching cohort** in SQLite (`_compute_cohort_stats`).
* This prevents an AI assistant from hallucinating penalty severity based on a single outlier fine that happened to land in `top_k=5`.

### Mitigation 4: Element-by-Element Reranking & Distinguishing Factors (Fixing Negation Blindness)
* Retrieval only produces *candidate* precedents; final comparison must be **element-by-element** (see [`skills/gdpr-precedent-checker/SKILL.md`](../skills/gdpr-precedent-checker/SKILL.md)).
* Pair the deterministic retriever with a structured LLM or cross-encoder pass that explicitly checks each **GDPR element & Art. 83(2) factor**: Lawful basis present? Notice given? Consent freely given & unbundled? Safeguards proportionate? Only then can an attorney distinguish a compliant architecture from a fined violation.

---

## 3. When Should You Still Add Dense Vectors?

Once you have structured facets + BM25 + full-cohort aggregation working cleanly:
* Adding a **late-stage semantic embedding channel** (e.g., embedding only the *Facts* summary of GDPRhub decisions or full DPA decisions with `text-embedding-3-large` or a local BGE/E5 model) as a **4th RRF channel** helps bridge synonym gaps (*"tracking pixels on checkout pages"* ↔ *"invisible web beacons without prior consent"*).
* Keep embeddings as **one recall signal inside RRF—never as the sole filter or sole basis for penalty estimation**.
