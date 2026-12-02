# Legal AI Engineering Blueprints & Architectural Teardowns

Articles, case studies, and reference architectures in the spirit of Uber's [*Building Uber's Redlining Agent*](https://www.uber.com/us/en/blog/building-ubers-redlining-agent/)—focused on **how engineering and legal teams actually build production legal AI systems** rather than high-level hype.

---

## Cross-Cutting Architectural Synthesis

| System / Organization | Form Factor | Orchestration & Retrieval Pattern | Hallucination & Drift Controls | Reported Impact / Metrics |
| :--- | :--- | :--- | :--- | :--- |
| **[Uber Legal Redlining Agent](https://www.uber.com/us/en/blog/building-ubers-redlining-agent/)** | Microsoft Word Add-in (React/TS) | Python + LangGraph + OpenSearch + Redis | Deterministic rules engine override + time-decay memory (~1-yr half-life) of past attorney edits | >20% faster contract review; ~91% decision accuracy |
| **[Harvey Multi-Agent Playbook Review](https://www.zenml.io/llmops-database/multi-agent-contract-playbook-review)** | Legal AI workspace | Orchestrator-worker parallel rule agents over versioned document branches | Conflict reconciliation pass + minimal-effective-edit bias + prompt caching | Risk classification 59% -> 77%; redline quality 53% -> 87% (latency 2.6m -> 3.8m) |
| **[Ironclad Retrieve-Then-Verify](https://ironcladapp.com/resources/articles/retrieve-then-verify-how-ironclads-ai-matches-playbook-rules-to-long-contracts)** | CLM contract editor | Two-stage bi-encoder clause retrieval + LLM cross-verification | Verifier stage filters false-positive matches on 100+ page agreements | High-precision playbook matching at long-contract scale |
| **[OpenAI DocuGPT](https://www.youtube.com/watch?v=F3zWv9wG5-o)** | Internal finance/legal data pipeline | OCR/vision ingestion + retrieval-augmented prompting | Explicit step-by-step provenance + ASC 606 / non-standard term flagging for human sign-off | ~50% reduction in review turnaround across 1,000+ monthly contracts |
| **[AWS Bedrock Multi-Agent eDiscovery](https://aws.amazon.com/blogs/machine-learning/build-an-intelligent-ediscovery-solution-using-amazon-bedrock-agents/)** | Cloud multi-agent pipeline | Supervisor + parallel specialist Bedrock agents (ESI, privilege, contracts) | Domain-scoped agent boundaries + structured audit logging | Parallelized ESI & privilege screening blueprint |
| **[Anthropic Legal & Context Engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)** | Claude Plugins / API Workflows | Playbook Markdown (`legal.local.md`) + Citations API + tool contracts | Character-span source citations + Green/Yellow/Red escalation rubrics | Verifiable clause-by-clause grounding |

---

## Detailed Blueprint Teardowns

### 1. Uber Engineering — *Scaling AI in Legal: Building Uber's Redlining Agent*
* **Primary Link:** [https://www.uber.com/us/en/blog/building-ubers-redlining-agent/](https://www.uber.com/us/en/blog/building-ubers-redlining-agent/)
* **Problem:** High-volume commercial negotiations stall on repetitive Microsoft Word Track Changes rounds where counsel compare counterparty markups against corporate playbooks.
* **Form Factor:** A native **Microsoft Word Add-in** (React + TypeScript) so attorneys never leave their redlining environment ("the lawyer keeps the pen").
* **Orchestration & Memory Stack:** Python + **LangGraph** backend backed by **OpenSearch** and **Redis**. Rather than relying purely on static playbook RAG—which produced brittle, overly defensive edits—Uber introduced an episodic memory of historical attorney decisions, capturing past edits and final human rationales.
* **Key Safeguards:**
  1. **Time-Decay Weighting:** Precedents decay with roughly a one-year half-life so recent shifts in risk appetite supersede stale negotiation postures.
  2. **Deterministic Rules Layer:** Hard-coded business boundaries sit *above* the LLM and override model recommendations on non-negotiable terms.
  3. **Human-Owned Tone:** Attorneys author the tone and negotiation persona instructions directly.
* **Reported Results:** >20% reduction in average contract review time and ~91% accuracy on AI-generated redline decisions in production.

---

### 2. Harvey — *Multi-Agent Architecture for Contract Playbook Review*
* **Case Study Link:** [https://www.zenml.io/llmops-database/multi-agent-contract-playbook-review](https://www.zenml.io/llmops-database/multi-agent-contract-playbook-review) (see also [Harvey Blog](https://www.harvey.ai/blog))
* **Problem:** Fixed linear prompt chains miss cross-clause interactions (e.g., an exception in Section 8 altering an indemnity cap in Section 14) and generate sweeping rewrites instead of surgical markups.
* **Architecture:** Migrated from a sequential chain to an **orchestrator-worker multi-agent system**:
  1. A **Lead Orchestrator** parses the agreement, establishes deal context, and maps applicable playbook rules.
  2. **Parallel Rule Workers** inspect versioned document branches concurrently, sharing deal context so edits stay consistent with defined terms.
  3. A **Reconciliation & Validation Pass** resolves overlapping edits across workers and enforces a *smallest effective edit* posture.
* **Production Trade-offs:** Trading sequential speed for parallel verification pushed average latency from 2.6 min to 3.8 min, while lifting risk classification from **59% to 77%** and redline rubric quality from **53% to 87%**. Production controls include state persistence, prompt caching, streaming, and task-specific model routing.

---

### 3. Ironclad — *Retrieve-Then-Verify for Long-Contract Playbook Matching*
* **Primary Link:** [https://ironcladapp.com/resources/articles/retrieve-then-verify-how-ironclads-ai-matches-playbook-rules-to-long-contracts](https://ironcladapp.com/resources/articles/retrieve-then-verify-how-ironclads-ai-matches-playbook-rules-to-long-contracts)
* **Problem:** Dumping 100-page agreements directly into long-context prompts inflates cost/latency and suffers from attention drift; naive top-k vector search produces high false-positive rates on nuanced legal obligations.
* **Architecture:** A two-stage **Retrieve-then-Verify** pipeline:
  1. **Retriever:** A fine-grained semantic retriever maps playbook rules to candidate contract clauses.
  2. **Verifier:** An LLM verification layer evaluates each candidate passage against the exact rule logic, rejecting near-miss false positives before surfacing redlines or risk flags.

---

### 4. OpenAI — *Turning Contracts into Searchable Data (DocuGPT)*
* **Video Case Study:** [https://www.youtube.com/watch?v=F3zWv9wG5-o](https://www.youtube.com/watch?v=F3zWv9wG5-o)
* **Problem:** Contract volume scaled past 1,000 agreements/month across PDFs, scans, and mobile photos with handwritten markups, creating manual data-entry bottlenecks for Legal and Finance.
* **Architecture:** Three-stage pipeline:
  1. **Multimodal Ingestion:** Normalizes digital PDFs, scans, and handwritten edits.
  2. **Retrieval-Augmented Prompting (RAP):** Dynamically pulls relevant sections and reasons against accounting/legal rules (e.g., ASC 606) while emitting step-by-step provenance.
  3. **Human-in-the-Loop Sign-Off:** Surfaces pre-populated structured records with non-standard terms flagged for counsel/finance verification before committing to downstream data warehouses.

---

### 5. AWS Machine Learning Blog — *Multi-Agent eDiscovery & Legal Document Review*
* **Blueprints:**
  * [Build an Intelligent eDiscovery Solution Using Amazon Bedrock Agents](https://aws.amazon.com/blogs/machine-learning/build-an-intelligent-ediscovery-solution-using-amazon-bedrock-agents/)
  * [Unlocking Enhanced Legal Document Review with Lexbe and Amazon Bedrock](https://aws.amazon.com/blogs/machine-learning/unlocking-enhanced-legal-document-review-with-lexbe-and-amazon-bedrock/)
* **Architecture Highlights:** Demonstrates a supervisor-worker multi-agent topology for electronically stored information (ESI): separate agents specialize in email thread triage, privilege detection, and contractual obligation extraction, backed by Bedrock Knowledge Bases and audit trails inside a VPC boundary.

---

### 6. Anthropic — *Context Engineering, Citations API & Legal Playbook Plugins*
* **Articles & Docs:**
  * [Effective Context Engineering for AI Agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)
  * [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
  * [Claude Citations API Documentation](https://platform.claude.com/docs/en/build-with-claude/citations)
  * Open-Source Plugin Reference: [`anthropics/knowledge-work-plugins`](https://github.com/anthropics/knowledge-work-plugins) (see the `legal` plugin for `/review-contract` and `/triage-nda`)
* **Architectural Takeaways for Lawyers:**
  * Replace monolithic system prompts with **structured, version-controlled playbooks** (`legal.local.md`) defining Green/Yellow/Red escalation thresholds.
  * Require **verifiable passage grounding** (e.g., Citations API character spans) on every risk claim so attorneys can audit outputs in seconds.

---

## Companion Reference Cookbooks & Talks

* **Anthropic Cookbooks:** [`anthropics/claude-cookbooks`](https://github.com/anthropics/claude-cookbooks) — Structured JSON outputs, RAG, prompt caching, and classification patterns adaptable to legal review.
* **OpenAI Cookbook:** [`openai/openai-cookbook`](https://github.com/openai/openai-cookbook) — Structured outputs, guardrails, and automated evaluation harnesses.
* **LlamaIndex Legal Knowledge Base:** [`run-llama/legal-kb`](https://github.com/run-llama/legal-kb) — Reference TypeScript indexing and retrieval blueprint for legal corpora.
* **AI Engineering Stockholm Talk Code:** [`MarcusElwin/ai-eng-sto-learnings-legal-agents`](https://github.com/MarcusElwin/ai-eng-sto-learnings-legal-agents) — Practical LangChain + PydanticAI notebook covering deterministic metadata extraction, policy guardrails, and deterministic statutory date calculators.
