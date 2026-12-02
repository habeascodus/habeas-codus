# Legal & Regulatory MCP (Model Context Protocol) Servers

The **Model Context Protocol (MCP)** lets AI-savvy attorneys connect Claude, Cursor, Windsurf, or custom LangGraph/PydanticAI agents directly to **live statutory databases, federal dockets, SEC filings, and Word `.docx` redlining engines** instead of relying on parametric model memory.

> [!IMPORTANT]
> Never grant an untrusted remote MCP server access to confidential client documents. For client contract drafting/redlining, run **local `stdio` MCP servers** (such as `adeu`) completely offline; reserve outbound network MCP servers for **public legal research** (case law, eCFR, GovInfo, SEC EDGAR).

---

## Verified Legal MCP Servers

| Repository | Transport & Runtime | License | Stars | Legal Data / Capabilities Exposed | Auth / Keys Required |
| :--- | :--- | :---: | :---: | :--- | :--- |
| [`dealfluence/adeu`](https://github.com/dealfluence/adeu) | `stdio` · Python / Node.js | `MIT` | 175 | Read `.docx` structure as Markdown, apply surgical edits with native OOXML Track Changes (`w:ins`/`w:del`), add margin comments, inspect/accept revisions | None (100% offline) |
| [`freelawproject/courtlistener-mcp`](https://github.com/freelawproject/courtlistener-mcp) | Python | `BSD-2-Clause` | 1 | Official Free Law Project MCP for CourtListener opinions, RECAP/PACER dockets, judges, oral arguments, and citation lookups | CourtListener API token |
| [`cyanheads/courtlistener-mcp-server`](https://github.com/cyanheads/courtlistener-mcp-server) | `stdio` & Streamable HTTP · TypeScript | `Apache-2.0` | 4 | Search 9M+ U.S. opinions, federal dockets, judge records, citation networks, and oral arguments | CourtListener API token |
| [`Vaquill-AI/courtlistener-mcp`](https://github.com/Vaquill-AI/courtlistener-mcp) | `stdio` / HTTP · Python | `MIT` | 5 | Combines CourtListener API v4 with Electronic Code of Federal Regulations (eCFR) search (34 tools). **Assessed in [`assessments/reports/courtlistener-mcp.md`](../assessments/reports/courtlistener-mcp.md).** | CourtListener token (eCFR is unauthenticated) |
| [`Travis-Prall/court-listener-mcp`](https://github.com/Travis-Prall/court-listener-mcp) | Python | `Unspecified` | 15 | CourtListener + eCFR + GovInfo regulatory/legislative integration | API tokens as applicable |
| [`khizar-anjum/courtlistener-mcp`](https://github.com/khizar-anjum/courtlistener-mcp) | `stdio` · TypeScript / npm | `MIT` | 3 | Natural-language precedent lookup and case outcome exploration across U.S. courts | CourtListener API token |
| [`beshkenadze/us-legal-tools`](https://github.com/beshkenadze/us-legal-tools) | `stdio` · TypeScript / Bun | `MIT` | 16 | Modular monorepo of SDKs + MCP servers for **eCFR**, **GovInfo**, **Federal Register**, **CourtListener**, and **DOL** | Optional GovInfo / CourtListener keys |
| [`leopoldodonnell/edgar-mcp`](https://github.com/leopoldodonnell/edgar-mcp) | `stdio` · C# / .NET 8 | `MIT` | 1 | SEC EDGAR company/CIK lookup, recent 10-K/10-Q/8-K filings, and structured XBRL facts | None (requires SEC `User-Agent` header) |
| [`agentic-ops/legal-mcp`](https://github.com/agentic-ops/legal-mcp) | `stdio` / SSE / HTTP · Python (FastMCP) | `AGPL-3.0` | 42 | Precedent retrieval, statute analysis, citation checks, and clause comparison tools *(requires `mcp<2` pin)*. **Assessed in [`assessments/reports/legal-mcp.md`](../assessments/reports/legal-mcp.md).** | Configurable / local dataset mode |

*(Note: [`Open-Source-Legal/OpenContracts`](https://github.com/Open-Source-Legal/OpenContracts) also ships an integrated MCP endpoint on top of its self-hosted document graph.)*

---

## Example Local MCP Client Configuration (`claude_desktop_config.json` / Cursor)

Below is a minimal pattern combining a **100% offline Word redlining MCP** (`adeu`) with a **public case-law research MCP** (`courtlistener-mcp-server`):

```json
{
  "mcpServers": {
    "adeu-docx-redliner": {
      "command": "uvx",
      "args": ["adeu-mcp"],
      "env": {}
    },
    "courtlistener": {
      "command": "npx",
      "args": ["-y", "courtlistener-mcp-server"],
      "env": {
        "COURTLISTENER_API_TOKEN": "YOUR_FREE_COURTLISTENER_TOKEN"
      }
    }
  }
}
```

> [!TIP]
> Before connecting any MCP server to real client workflows, inspect its exposed tool list and run a deterministic offline capability probe using [`assessor/`](../assessor/) to verify input schemas, error handling, and whether it attempts unintended outbound HTTP calls.
