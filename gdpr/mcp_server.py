"""Pure-stdlib stdio MCP server exposing local GDPR enforcement precedent tools."""

from __future__ import annotations

import json
import sys
from typing import Any

from gdpr.matcher import check_fact_pattern, corpus_stats, get_case, lookup_article

SERVER_INFO = {"name": "habeas-codus-gdpr-mcp", "version": "0.1.0"}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "check_gdpr_fact_pattern",
        "description": (
            "Evaluate a proposed or actual company activity/fact pattern against ~3,460+ local "
            "GDPR enforcement decisions using hybrid Conduct-Facet + Article + BM25 RRF search "
            "and full-cohort penalty statistics."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Description of the company's data processing activity or incident.",
                },
                "sector": {"type": "string", "description": "Optional sector filter."},
                "country": {"type": "string", "description": "Optional EEA/EU country filter."},
                "top_k": {"type": "integer", "default": 10, "minimum": 1, "maximum": 30},
            },
            "required": ["query"],
        },
    },
    {
        "name": "lookup_gdpr_article",
        "description": "Look up enforcement decisions and empirical fine percentiles for a specific GDPR Article (e.g., 'Art. 32' or 'Art. 6(1)(a)').",
        "inputSchema": {
            "type": "object",
            "properties": {
                "article": {"type": "string", "description": "GDPR article reference."},
                "country": {"type": "string", "description": "Optional country filter."},
                "top_k": {"type": "integer", "default": 10, "minimum": 1, "maximum": 30},
            },
            "required": ["article"],
        },
    },
    {
        "name": "get_gdpr_case",
        "description": "Fetch full metadata for a specific EnforcementTracker decision by ETid (e.g., 'ETid-1900').",
        "inputSchema": {
            "type": "object",
            "properties": {
                "etid": {"type": "string", "description": "EnforcementTracker ID such as 'ETid-1900'."}
            },
            "required": ["etid"],
        },
    },
    {
        "name": "get_gdpr_stats",
        "description": "Return summary statistics, top countries, conduct patterns, and articles in the local GDPR enforcement corpus.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _send(msg: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def _handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": []}}

    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"prompts": []}}

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "check_gdpr_fact_pattern":
                out = check_fact_pattern(
                    query=args["query"],
                    sector=args.get("sector"),
                    country=args.get("country"),
                    top_k=int(args.get("top_k", 10)),
                )
            elif name == "lookup_gdpr_article":
                out = lookup_article(
                    article=args["article"],
                    country=args.get("country"),
                    top_k=int(args.get("top_k", 10)),
                )
            elif name == "get_gdpr_case":
                out = get_case(etid=args["etid"])
                if out is None:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": f"Case {args['etid']} not found."}],
                            "isError": True,
                        },
                    }
            elif name == "get_gdpr_stats":
                out = corpus_stats()
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {name}"},
                }

            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(out, indent=2)}],
                    "isError": False,
                },
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Tool execution error: {exc}"}],
                    "isError": True,
                },
            }

    if req_id is not None:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    return None


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = _handle_request(req)
        if resp is not None:
            _send(resp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
