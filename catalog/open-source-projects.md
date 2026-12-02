# Open-Source Legal AI Projects & Developer Building Blocks

A curated inventory of verified open-source repositories for attorneys and legal engineers building **document parsers, native Word redlining tools, contract review platforms, citation verifiers, rules-as-code engines, and agent skills**.

---

## 1. Native DOCX Redlining & OpenXML Toolkits

Building an Uber-style redlining agent requires reading messy `.docx` XML and writing back valid Office Open XML Track Changes (`w:ins`, `w:del`, and margin comments) without corrupting numbering or styles.

| Project | Stack & License | Stars | Offline / Local | What It Does & When to Use It |
| :--- | :--- | :---: | :---: | :--- |
| [`dealfluence/adeu`](https://github.com/dealfluence/adeu) | Python & Node.js · `MIT` | 175 | Yes | Translates `.docx` files into a clean Markdown Virtual DOM for LLMs and compiles edits back into native OOXML Track Changes and comments. Includes a built-in MCP server. **Assessed in [`assessments/reports/adeu.md`](../assessments/reports/adeu.md).** |
| [`JSv4/Docxodus`](https://github.com/JSv4/Docxodus) | C# / .NET / WASM / Python · `MIT` | 123 | Yes | Upgraded Open-Xml-PowerTools toolkit offering faithful DOCX-to-HTML rendering, Word-grade redlines with move detection, and anchor-addressed Markdown for LLM agents. Ideal if you want browser WASM or .NET fidelity. |
| [`houfu/redlines`](https://github.com/houfu/redlines) | Python · `MIT` | 162 | Yes | Lightweight text-comparison library rendering legal-style inline strikethroughs/additions in Markdown, HTML, terminal, and DOCX/structured outputs. **Assessed in [`assessments/reports/redlines.md`](../assessments/reports/redlines.md).** |
| [`evolsb/legal-redline-tools`](https://github.com/evolsb/legal-redline-tools) | Python · `MIT` | 65 | Yes | Turns structured contract-review JSON into native tracked-changes `.docx` files and redline PDFs matching law-firm deliverables. |

---

## 2. Document Ingestion, Layout Parsing & Assembly

| Project | Stack & License | Stars | Offline / Local | What It Does & When to Use It |
| :--- | :--- | :---: | :---: | :--- |
| [`docling-project/docling`](https://github.com/docling-project/docling) | Python · `MIT` | 71,299 | Yes | High-precision PDF/DOCX layout parser preserving reading order, tables, and section hierarchy into Markdown/JSON—essential before clause chunking. |
| [`jhpyle/docassemble`](https://github.com/jhpyle/docassemble) | Python / YAML / JS · `MIT` | 1,020 | Yes | Battle-tested open-source expert system for guided legal intake interviews and deterministic PDF/DOCX document assembly. |

---

## 3. End-to-End Open-Source Legal AI & Contract Platforms

| Project | Stack & License | Stars | Offline / Local | What It Does & When to Use It |
| :--- | :--- | :---: | :---: | :--- |
| [`Open-Source-Legal/OpenContracts`](https://github.com/Open-Source-Legal/OpenContracts) | Python / TypeScript · `MIT` | 1,566 | Yes | Self-hosted document intelligence & DMS platform for the agentic web: structural PDF annotation, vector/graph indexing, structured extractions, and built-in MCP endpoints. |
| [`LegalQuants/lq-ai`](https://github.com/LegalQuants/lq-ai) | Python · `Apache-2.0` | 164 | Yes (Ollama / BYOK) | Self-hosted legal AI workspace featuring matter-scoped projects, playbook contract review, citation verification, and MCP tool execution. |
| [`itzneel05/redline`](https://github.com/itzneel05/redline) | Python · `MIT` | 0 | Yes (Ollama) | Minimal local-first contract red-flag scanner running open-weight models offline via Ollama so client agreements never leave the machine. |

---

## 4. Citation Parsing, Legal NLP & Rules-as-Code

| Project | Stack & License | Stars | Offline / Local | What It Does & When to Use It |
| :--- | :--- | :---: | :---: | :--- |
| [`freelawproject/eyecite`](https://github.com/freelawproject/eyecite) | Python · `BSD-2-Clause` | 307 | Yes | Production-grade citation parser used across CourtListener's corpus. Extracts full, short, statutory, *Id.*, and *supra* citations and resolves antecedents deterministically. **Assessed in [`assessments/reports/eyecite.md`](../assessments/reports/eyecite.md).** |
| [`freelawproject/juriscraper`](https://github.com/freelawproject/juriscraper) | Python · `BSD-2-Clause` | 669 | No (scrapes court sites) | Scrapers and parsers for U.S. federal and state court dockets, opinions, and oral arguments. |
| [`freelawproject/courtlistener`](https://github.com/freelawproject/courtlistener) | Python · `BSD-2-Clause` | 1,081 | Self-hostable | Full open-source codebase powering CourtListener and the RECAP archive. |
| [`CatalaLang/catala`](https://github.com/CatalaLang/catala) | OCaml · `Apache-2.0` | 2,463 | Yes | Domain-specific language for literate programming of statutes, tax codes, and eligibility rules using formal default logic—eliminating arithmetic/rule hallucinations. |
| [`LexPredict/lexpredict-lexnlp`](https://github.com/LexPredict/lexpredict-lexnlp) | Python · `AGPL-3.0` | 802 | Yes | Classical NLP extractors for legal sentence segmentation, monetary amounts, dates, durations, and contract clauses. *(Note `AGPL-3.0` copyleft license.)* |

---

## 5. Legal Agent Skill Packs, Playbooks & RAG Prototypes

| Project | Stack & License | Stars | Offline / Local | What It Does & When to Use It |
| :--- | :--- | :---: | :---: | :--- |
| [`anthropics/knowledge-work-plugins`](https://github.com/anthropics/knowledge-work-plugins) | Markdown / Plugin JSON · `Apache-2.0` | 37,499 | Yes (markdown specs) | Includes the official `legal` plugin (`/review-contract`, `/triage-nda`) with Green/Yellow/Red playbook scaffolding (`legal.local.md`). **Assessed in [`assessments/reports/claude-legal-plugin.md`](../assessments/reports/claude-legal-plugin.md).** |
| [`ThomasMoreAI/legal-skills-open`](https://github.com/ThomasMoreAI/legal-skills-open) | Markdown (`SKILL.md`) / Python · `Apache-2.0` | 149 | Yes | Large open library of `SKILL.md` legal workflows across multiple jurisdictions for MCP-compatible agents. |
| [`rohasnagpal/legal-ai-skills`](https://github.com/rohasnagpal/legal-ai-skills) | JavaScript / Markdown · `MIT` | 222 | Yes | Multi-persona legal workflow skill collection organized around practice specialties and jurisdiction counsels. |
| [`judicialmind/legal-agents`](https://github.com/judicialmind/legal-agents) | JavaScript / Markdown · `MIT` | 10 | Yes | 30 modular Markdown agent definitions spanning corporate, litigation, IP, e-discovery, and compliance. |
| [`eyaya/High-Precision-Contract-Advisor-RAG`](https://github.com/eyaya/High-Precision-Contract-Advisor-RAG) | JavaScript / Python · `Unspecified` | 15 | Requires LLM API | Reference Contract Q&A RAG application demonstrating clause-grounded retrieval. |
| [`lixx21/legal-document-assistant`](https://github.com/lixx21/legal-document-assistant) | Python / Postgres / ES · `Unspecified` | 109 | Hybrid | RAG pipeline combining PostgreSQL, Elasticsearch, Airflow ingestion, and Streamlit UI for legal research. |

---

## 6. Curated LegalTech Directories

* [`Vaquill-AI/awesome-legaltech`](https://github.com/Vaquill-AI/awesome-legaltech) (278 stars) — Broad index of open-source legal platforms, datasets, models, and MCP servers.
* [`chen-friedman/awesome-legaltech`](https://github.com/chen-friedman/awesome-legaltech) (35 stars, `CC0-1.0`) — Jurisdiction-tagged directory covering contract analytics, e-discovery, and RAG.
* [`tanko-r/awesome-legal-tech`](https://github.com/tanko-r/awesome-legal-tech) (35 stars) — Large searchable compilation of legal tech tools and repositories.
* [`ishandutta2007/Awesome-Legal`](https://github.com/ishandutta2007/Awesome-Legal) (20 stars, `MIT`) — Focused on legal AI agents and workflow automation.
