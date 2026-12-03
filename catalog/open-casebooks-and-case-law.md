# Open Casebooks, Case Law & Legal Education Resources

## Is `google/opencasebook` still maintained?

No. [`google/opencasebook`](https://github.com/google/opencasebook) is archived; its last push was 2020-09-07. The actively maintained successor is Harvard Library Innovation Lab's [H2O / Open Casebook](https://github.com/harvard-lil/h2o), which powers opencasebook.org.

> Verified 2026-12-01 via the GitHub API (stars, license, last push, archived flag); only non-archived resources with activity in the past 12 months are listed unless noted. Summaries are descriptive, not endorsements. Check each license and test the tool yourself before relying on it for client work.

## Maintained

### Case-law API client

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`ds-caselaw-custom-api-client`](https://github.com/nationalarchives/ds-caselaw-custom-api-client) | `MIT` | 10 | 2026-12-02 | Python client for the API behind the UK Find Case Law service. |

### Case-law database (service)

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`CourtListener site and bulk data`](https://www.courtlistener.com/) | `Public-domain data; see site terms` | — | 2026-12-01 | Free search for U.S. federal and state opinions, with dockets and judge records. [Coverage, API, and bulk data](legal-data-and-benchmarks.md#1-public-legal-data-apis--downloads) |
| [`UK Find Case Law service`](https://caselaw.nationalarchives.gov.uk/) | `Open Justice Licence (per site)` | — | 2026-12-01 | Live UK National Archives portal for court and tribunal judgments. |

### Case-law database/platform

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`CourtListener (Free Law Project)`](https://github.com/freelawproject/courtlistener) | `Non-standard / unverified` | 1,081 | 2026-12-02 | Source code of CourtListener, the free searchable archive of US court opinions, dockets, oral arguments and judges, with REST API and bulk data. |
| [`Open Legal Data Platform (OLDP)`](https://github.com/openlegaldata/oldp) | `MIT` | 164 | 2026-12-01 | Django app for storing, searching and serving court decisions and laws with an API, originating from the German Open Legal Data project. |

### Case-law platform

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`Find Case Law public UI (UK National Archives)`](https://github.com/nationalarchives/ds-caselaw-public-ui) | `MIT` | 17 | 2026-12-02 | Open-source front end of the UK National Archives' Find Case Law service, which publishes UK court and tribunal judgments. |
| [`oldp-de`](https://github.com/openlegaldata/oldp-de) | `MIT` | 6 | 2026-11-09 | German-jurisdiction configuration and data tooling for OLDP. |

### Case-law publishing

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`Find Case Law editor UI`](https://github.com/nationalarchives/ds-caselaw-editor-ui) | `MIT` | 6 | 2026-12-02 | Editorial interface used to review and publish judgments in the UK Find Case Law service. |

### Citation extraction

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`eyecite`](https://github.com/freelawproject/eyecite) | `BSD-2-Clause` | 307 | 2026-12-01 | Python library that finds and parses legal citations (case, statute, law journal, id./supra) in text. |

### Court data scraping

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`juriscraper`](https://github.com/freelawproject/juriscraper) | `BSD-2-Clause` | 669 | 2026-12-02 | Python scrapers and parsers for US federal and state court opinion pages, oral arguments and PACER-related data. |

### Document automation

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`docassemble`](https://github.com/jhpyle/docassemble) | `MIT` | 1,020 | 2026-11-25 | Open-source platform for guided interviews and document assembly, widely used by legal-aid organizations. |

### Document processing

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`doctor`](https://github.com/freelawproject/doctor) | `BSD-2-Clause` | 140 | 2026-11-26 | Microservice for converting and extracting text from legal documents, used in CourtListener pipelines. |

### Government legal data

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`usgpo/bulk-data`](https://github.com/usgpo/bulk-data) | `Non-standard / unverified` | 389 | 2026-06-11 | US GPO documentation for bulk XML downloads of the Federal Register, CFR, bills and statutes. |

### Legal AI benchmark

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`LegalBench`](https://github.com/HazyResearch/legalbench) | `Non-standard / unverified` | 662 | 2026-03-30 | Collaboratively built benchmark of legal reasoning tasks for evaluating LLMs; HF dataset nguha/legalbench (CC-BY-4.0) also updated 2026-03-30. |

### Legal NLP (India)

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`OpenNyAI (Opennyai)`](https://github.com/OpenNyAI/Opennyai) | `MIT` | 103 | 2026-04-01 | Python library with pretrained pipelines for Indian court judgments (NER, rhetorical roles). |

### Legal benchmark

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`LEXTREME (Hugging Face data)`](https://huggingface.co/datasets/joelniklaus/lextreme) | `CC-BY-4.0` | — | 2026-05-20 | Multilingual legal NLP benchmark; dataset card updated 2026-05-20 though the GitHub code repo is idle since 2023. |

### Legal dataset

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`Pile of Law (Hugging Face)`](https://huggingface.co/datasets/pile-of-law/pile-of-law) | `CC-BY-NC-SA-4.0` | — | 2026-07-18 | Roughly 256GB of English legal and administrative text for pretraining; HF page last modified 2026-07-18. |
| [`Open Australian Legal Corpus (Hugging Face)`](https://huggingface.co/datasets/isaacus/open-australian-legal-corpus) | `Other (per-document licences)` | — | 2026-03-07 | Corpus of Australian federal and state legislation, regulations and court decisions; last modified 2026-03-07. |

### Legal reference data

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`reporters-db`](https://github.com/freelawproject/reporters-db) | `BSD-2-Clause` | 143 | 2026-11-30 | Machine-readable database of US case-law reporters, abbreviations and variations that underpins citation parsing. |
| [`courts-db`](https://github.com/freelawproject/courts-db) | `BSD-2-Clause` | 120 | 2026-12-01 | Structured database of US courts with names, jurisdictions and regex patterns for identifying courts in text. |
| [`ds-caselaw-utils`](https://github.com/nationalarchives/ds-caselaw-utils) | `MIT` | 6 | 2026-12-02 | Shared utilities and court/neutral-citation metadata for UK case-law services. |

### Legal-aid tooling

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`docassemble-AssemblyLine`](https://github.com/SuffolkLITLab/docassemble-AssemblyLine) | `MIT` | 75 | 2026-11-30 | Framework from Suffolk's Legal Innovation and Technology Lab for building court-form and document-assembly interviews on docassemble. |
| [`ALKiln`](https://github.com/SuffolkLITLab/ALKiln) | `MIT` | 18 | 2026-11-30 | Automated end-to-end test framework for docassemble interviews. |

### Legislation API

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`legislation.gov.uk developer docs`](https://www.legislation.gov.uk/developer) | `Open Government Licence (per site)` | — | 2026-11-26 | Official UK legislation site with documented API and data; developer page last modified 2026-11-26. |

### Legislative data

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`congress-legislators`](https://github.com/unitedstates/congress-legislators) | `CC0-1.0` | 2,478 | 2026-12-01 | Public-domain dataset of members of the US Congress with IDs, terms and committees. |
| [`Open States scrapers`](https://github.com/openstates/openstates-scrapers) | `GPL-3.0` | 929 | 2026-12-01 | Scrapers for state legislatures' bills, votes and legislators feeding the Open States API. |

### Legislative data tooling

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`unitedstates/congress`](https://github.com/unitedstates/congress) | `CC0-1.0` | 1,070 | 2026-10-03 | Tools that collect bill, vote and amendment data from official US government sources. |

### Link preservation

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`Perma.cc (Harvard LIL)`](https://github.com/harvard-lil/perma) | `No license file in repo` | 540 | 2026-12-01 | Source for Perma.cc, a service that archives web pages so cited links in legal documents do not rot. |

### Open casebook platform

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`harvard-lil/h2o (Open Casebook)`](https://github.com/harvard-lil/h2o) | `AGPL-3.0` | 44 | 2026-11-27 | Web app from Harvard's Library Innovation Lab for authoring, remixing and reading open casebooks and other open educational resources, powering opencasebook.org. |

### Open legal data

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`judge-pics`](https://github.com/freelawproject/judge-pics) | `Non-standard / unverified` | 33 | 2026-11-23 | Collection of openly licensed photographs of US judges with metadata, used by CourtListener's judge database. |

### Open legal education

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`CALI`](https://www.cali.org/) | `Varies by resource` | — | 2026-12-01 | Nonprofit consortium of law schools offering free interactive lessons and open casebooks; site live. |

### Redaction safety

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`x-ray`](https://github.com/freelawproject/x-ray) | `BSD-2-Clause` | 838 | 2026-11-20 | Python tool that detects bad redactions in PDFs, where text beneath black boxes is still recoverable. |

### Textbook authoring tool

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`Pressbooks`](https://github.com/pressbooks/pressbooks) | `GPL-3.0` | 466 | 2026-12-02 | WordPress-based open-source book-production platform used by many law schools and libraries to publish open textbooks, exporting to web, PDF and EPUB. |

### Web archiving

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`Scoop (Harvard LIL)`](https://github.com/harvard-lil/scoop) | `MIT` | 218 | 2026-09-25 | High-fidelity web capture library producing WARC/WACZ archives, built for Perma.cc and evidence preservation. |

### education

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`SuffolkLITLab/legal-tech-class`](https://github.com/SuffolkLITLab/legal-tech-class) | `Non-standard / unverified` | 34 | 2026-11-04 | Course materials for a law school class built around the docassemble platform. |

### open-casebook

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`CALI list of free/open casebooks`](https://www.cali.org/content/list-freeopen-casebooks) | `Varies per casebook (page (c) CALI)` | — | 2026-01-21 | Curated list of non-CALI free or open US casebooks by subject; page last updated 2026-01-21, newest entry Religion in the Law 2nd ed. (Jan 2026). |

## Unmaintained or Frozen (for reference)

| Resource | License | Stars | Last Activity | What It Does |
| :--- | :--- | :---: | :---: | :--- |
| [`google/opencasebook`](https://github.com/google/opencasebook) | `CC-BY-4.0` | 83 | 2020-09-07 | Google's Open Source Casebook project. Reason: archived on GitHub, last push 2020-09-07. |
| [`harvard-lil/capstone (CAP)`](https://github.com/harvard-lil/capstone) | `MIT` | 197 | 2024-09-10 | Caselaw Access Project code. Reason: archived. |
| [`CAP static data`](https://static.case.law/) | `CC0` | — | 2024-09-03 | Live bulk host of US cases through 2018, but frozen: metadata last modified 2024-09-03. Reason: static, not updated. |
| [`harvard-lil/cap-examples`](https://github.com/harvard-lil/cap-examples) | `MIT` | 70 | 2022-09-13 | Example notebooks for CAP. Reason: archived. |
| [`LexNLP`](https://github.com/LexPredict/lexpredict-lexnlp) | `AGPL-3.0` | 802 | 2024-05-27 | NLP library for extracting entities from contracts. Reason: no activity since 2024-05. |
| [`ContraxSuite`](https://github.com/LexPredict/lexpredict-contraxsuite) | `AGPL-3.0` | 190 | 2023-02-16 | Contract analytics platform. Reason: no activity since 2023-02. |
| [`unitedstates/citation`](https://github.com/unitedstates/citation) | `CC0-1.0` | 255 | 2020-06-07 | Legal-citation extractor. Reason: no commits since 2020; eyecite is the active alternative. |
| [`usgpo/link-service`](https://github.com/usgpo/link-service) | `Non-standard / unverified` | 121 | 2024-03-27 | GPO citation link service. Reason: no activity since 2024-03. |
| [`CUAD`](https://github.com/The-Atticus-Project/cuad) | `Non-standard / unverified` | 579 | 2023-07-13 | Annotated commercial contracts dataset. Reason: repo idle since 2023-07. |
| [`LexGLUE`](https://github.com/coastalcph/lex-glue) | `Non-standard / unverified` | 275 | 2025-07-23 | English legal NLU benchmark. Reason: last push 2025-07-23, before the cutoff. |
| [`Multi Legal Pile`](https://huggingface.co/datasets/joelniklaus/Multi_Legal_Pile) | `CC-BY-NC-SA-4.0` | — | 2024-01-12 | Multilingual legal corpus. Reason: no updates since 2024-01. |
| [`LEXTREME (GitHub code)`](https://github.com/JoelNiklaus/LEXTREME) | `Non-standard / unverified` | 25 | 2023-12-28 | Benchmark code. Reason: no activity since 2023-12. |
| [`Law-AI/summarization`](https://github.com/Law-AI/summarization) | `Non-standard / unverified` | 227 | 2022-11-09 | Indian judgment summarization. Reason: no activity since 2022. |
| [`MultiEURLEX`](https://github.com/nlpaueb/multi-eurlex) | `Non-standard / unverified` | 40 | 2022-06-07 | EU legislation classification dataset. Reason: no activity since 2022. |
| [`i-dot-ai/lex-graph`](https://github.com/i-dot-ai/lex-graph) | `MIT` | 26 | 2026-04-24 | UK legislation graph tooling. Reason: archived. |
| [`pressbooks-lti-provider`](https://github.com/pressbooks/pressbooks-lti-provider) | `GPL-3.0` | 5 | 2022-09-12 | LTI plugin for Pressbooks. Reason: archived. |

