# Blueprint 02: Grounded Legal Research & Citation-Verified MCP Pipeline

General-purpose LLMs hallucinate case names, reporter volumes, and statutory subsections when answering from parametric memory. This blueprint wires **Model Context Protocol (MCP)** primary-law servers together with **deterministic citation extraction (`eyecite`)** so every legal assertion is backed by a verified primary source.

---

## 1. Architecture Flow

```mermaid
flowchart LR
    Q["Attorney Research Question"] --> A["Research Agent (Claude / Cursor / LangGraph)"]
    A -->|"MCP tools/call"| CL["CourtListener MCP (Opinions & Dockets)"]
    A -->|"MCP tools/call"| EC["eCFR / GovInfo MCP (Regulations & Statutes)"]
    CL --> D["Draft Memo with Verbatim Quotes"]
    EC --> D
    D --> V["Deterministic Citation Gate (freelawproject/eyecite)"]
    V -->|"Extract & Resolve Id./supra"| L["Cross-Check Against Retrieved MCP Corpus"]
    L -->|"Unverified Citation"| A
    L -->|"100% Grounded"| OUT["Attorney-Ready Research Memo"]
```

---

## 2. Deterministic Post-Generation Verification with `eyecite`

Never ship a generated brief or research memo without running a deterministic citation check that:
1. Extracts every case, statute, *Id.*, and *supra* citation via [`freelawproject/eyecite`](https://github.com/freelawproject/eyecite).
2. Resolves short-form references back to their full antecedent citation.
3. Confirms every normalized citation appeared in the tool outputs retrieved during the session (zero fabricated reporters).

```python
from __future__ import annotations

from eyecite import get_citations, resolve_citations
from eyecite.models import FullCaseCitation, IdCitation, SupraCitation


def verify_memo_citations(memo_text: str, retrieved_citations: set[str]) -> dict:
    """Extract all citations from an LLM memo and flag any not grounded in MCP results."""
    citations = get_citations(memo_text)
    resolutions = resolve_citations(citations)

    verified: list[str] = []
    unverified: list[str] = []
    unresolved_short_forms: list[str] = []

    for cite in citations:
        if isinstance(cite, FullCaseCitation):
            normalized = cite.corrected_citation()
            if normalized in retrieved_citations:
                verified.append(normalized)
            else:
                unverified.append(normalized)
        elif isinstance(cite, (IdCitation, SupraCitation)):
            # Check whether eyecite resolved the short form to a known antecedent
            resolved = any(cite in group for group in resolutions.values())
            if not resolved:
                unresolved_short_forms.append(cite.matched_text())

    return {
        "total_extracted": len(citations),
        "verified": sorted(set(verified)),
        "unverified": sorted(set(unverified)),
        "unresolved_short_forms": unresolved_short_forms,
        "passes_grounding_gate": len(unverified) == 0 and len(unresolved_short_forms) == 0,
    }
```

---

## 3. Recommended MCP Server Wiring

Combine:
* **Case Law & Dockets:** [`freelawproject/courtlistener-mcp`](https://github.com/freelawproject/courtlistener-mcp) or [`cyanheads/courtlistener-mcp-server`](https://github.com/cyanheads/courtlistener-mcp-server)
* **Federal Regulations & Statutes:** [`beshkenadze/us-legal-tools`](https://github.com/beshkenadze/us-legal-tools) (eCFR, GovInfo, Federal Register)
* **SEC Filings & Material Contracts:** [`leopoldodonnell/edgar-mcp`](https://github.com/leopoldodonnell/edgar-mcp)

See [`catalog/mcp-servers.md`](../catalog/mcp-servers.md) for transport modes, API key requirements, and client JSON configuration snippets.
