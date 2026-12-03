# Capability Dossier: CourtListener + eCFR MCP Server (Vaquill-AI)

* **Repository:** [https://github.com/Vaquill-AI/courtlistener-mcp](https://github.com/Vaquill-AI/courtlistener-mcp)
* **Category:** `mcp-servers` · **Probe Type:** `mcp_protocol`
* **License:** `MIT`
* **Assessed At (UTC):** `2026-12-02T05:04:58Z`
* **Target Commit SHA:** `9078d090ebc16b9bbd15e8034327b9adad6c5223`
* **Execution Sandbox:** `host-venv (not isolated)`
* **Result:** `PASS` · assertions passed: **4/4** · smoke-test score: 100.0/100
* **Scoring note:** only measured dimensions count; unmeasured ones are shown as `not measured`. This is a smoke test on a few synthetic fixtures, not an accuracy benchmark.
* **Ran Without Network Access (best effort, proxy-blocked):** `YES`
* **Cold Start / Probe Duration:** `1.63s` / `3.25s`

---

## Dimension Scorecard

| Dimension | Weight | Score |
| :--- | :---: | :---: |
| Reproducibility & Cold Start | 20% | 100.0 |
| Interface & Protocol Surface | 15% | 100.0 |
| Functional Checks (fraction of assertions passed) | 40% | 100.0 |
| Confidentiality & Offline Posture | 15% | not measured |
| Attorney Ergonomics & Provenance | 10% | not measured |

## Key Empirical Findings

* Provisioned `courtlistener-mcp` in 1.63s at commit `9078d090eb`.
* Live MCP stdio handshake discovered 34 tools, 0 resources, and 0 prompts.
* Designed as a live primary-law API wrapper (CourtListener/eCFR); verified graceful offline degradation when external network/tokens are absent.

## Probe Assertions

| Assertion | Result | Empirical Detail |
| :--- | :---: | :--- |
| `mcp_stdio_initialize_handshake` | **PASS** | Initialized `CourtListener MCP Server` over stdio |
| `mcp_surface_discovery` | **PASS** | Exposed 34 tools, 0 resources, 0 prompts |
| `offline_tool_execution_or_degradation` | **PASS** | Executed `citation_extract_citations_from_text` offline cleanly |
| `structured_mcp_error_handling` | **PASS** | Returned structured JSON-RPC / MCP error envelope on invalid tool name |

## Discovered Surface & Telemetry

```json
{
  "server_info": {
    "name": "CourtListener MCP Server",
    "version": "4.2.6"
  },
  "instructions": "Model Context Protocol server providing LLMs with access to the CourtListener legal database. This server enables searching for legal opinions, cases, audio recordings, dockets, and people in the legal system. It also provides citation lookup, parsing, and validation tools using both the CourtListener API and citeurl library. Available tools include: search operations for opinions/cases/audio/dockets/people, get operations for specific records by ID, and comprehensive citation tools for parsing, validating, and looking up legal citations.",
  "tools": [
    "citation_batch_lookup_citations",
    "citation_enhanced_citation_lookup",
    "citation_extract_citations_from_text",
    "citation_lookup_citation",
    "citation_parse_citation_with_citeurl",
    "citation_verify_citation_format",
    "ecfr_get_ancestry",
    "ecfr_get_daily_search_counts",
    "ecfr_get_hierarchy_search_counts",
    "ecfr_get_search_count",
    "ecfr_get_search_suggestions",
    "ecfr_get_search_summary",
    "ecfr_get_source_xml",
    "ecfr_get_title_search_counts",
    "ecfr_get_title_structure",
    "ecfr_get_title_versions",
    "ecfr_list_agencies",
    "ecfr_list_all_corrections",
    "ecfr_list_corrections_by_title",
    "ecfr_list_titles",
    "ecfr_search_regulations",
    "get_audio",
    "get_cluster",
    "get_court",
    "get_docket",
    "get_opinion",
    "get_person",
    "search_audio",
    "search_dockets",
    "search_dockets_with_documents",
    "search_opinions",
    "search_people",
    "search_recap_documents",
    "status"
  ],
  "resources_count": 0,
  "prompts_count": 0,
  "sample_tool_call": {
    "tool": "citation_extract_citations_from_text",
    "response_preview": "{\"jsonrpc\": \"2.0\", \"id\": 5, \"result\": {\"content\": [{\"text\": \"{\\\"total_citations\\\":10,\\\"citations\\\":[{\\\"text\\\":\\\"Fed. R. Civ. P. 12(b)(6)\\\",\\\"tokens\\\":{\\\"rule\\\":\\\"12\\\",\\\"subsection\\\":\\\"(b)(6)\\\"},\\\"template\\\":\\\"Federal Rules of Civil Procedure\\\",\\\"URL\\\":\\\"https://www.law.cornell.edu/rules/frcp/rule_12#rule_12_b_6\\\",\\\"canonical_name\\\":\\\"Fed. R. Civ. P. 12(b)(6)\\\"},{\\\"text\\\":\\\"556 U.S. 662, 678\\\",\\\"tokens\\\":{\\\"reporter\\\":\\\"us\\\",\\\"volume\\\":\\\"556\\\",\\\"page\\\":\\\"662\\\",\\\"pincite\\\":\\\"678\\\",\\\"footnote\\\":nul"
  }
}
```

_Raw JSON artifact: [`assessments/results/courtlistener-mcp.json`](../results/courtlistener-mcp.json)_
