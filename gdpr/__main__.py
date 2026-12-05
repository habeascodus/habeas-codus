"""CLI entrypoint for syncing and querying the local GDPR enforcement corpus."""

from __future__ import annotations

import argparse
import json
import sys

from gdpr.matcher import check_fact_pattern, corpus_stats, get_case, lookup_article
from gdpr.store import DEFAULT_DB_PATH, DEFAULT_GDPRHUB_JSONL, DEFAULT_TRACKER_JSONL, build_sqlite_index
from gdpr.sync import sync_enforcement_tracker, sync_gdprhub_samples


def _format_eur(val: int | None) -> str:
    if val is None:
        return "Non-monetary / Unknown"
    return f"EUR {val:,}"


def _print_check_report(res: dict) -> None:
    qa = res["query_analysis"]
    cs = res["cohort_statistics"]
    print("=== GDPR Fact-Pattern Precedent Check ===")
    print(f"Activity:         {res['query']}")
    print(f"Conduct Patterns: {', '.join(qa['conduct_tags']) or 'None inferred (BM25 fallback)'}")
    print(f"Likely Articles:  {', '.join(qa['likely_articles']) or 'None inferred'}")
    if qa["risk_signals"]:
        print(f"Risk Signals:     {', '.join(qa['risk_signals'])}")
    print("")
    print(f"--- Full Precedent Cohort ({cs['cohort_size']} matching decisions, {cs['fined_count']} fined) ---")
    print(
        f"Fine Range (EUR): min={_format_eur(cs['min_fine_eur'])} | "
        f"median={_format_eur(cs['median_fine_eur'])} | "
        f"p75={_format_eur(cs['p75_fine_eur'])} | "
        f"max={_format_eur(cs['max_fine_eur'])}"
    )
    print(
        "Top Cited Articles: "
        + ", ".join(f"{x['article']} ({x['count']})" for x in cs["top_articles"])
    )
    print("")
    print("--- Top Analogous Precedents (Hybrid RRF Ranking) ---")
    for idx, p in enumerate(res["top_precedents"], start=1):
        print(
            f"{idx:2d}. [{p['etid']}] {p['country']} | {p['date']} | {_format_eur(p['fine_eur'])} | "
            f"{p['controller'] or p['sector']} | {p['quoted_articles_raw']}"
        )
        print(f"    Violation: {p['violation_type']} (tags: {', '.join(p['matched_tags']) or 'fts'})")
    if res["gdprhub_deep_cases"]:
        print("")
        print("--- GDPRhub Detailed Summaries (Facts & Holding) ---")
        for g in res["gdprhub_deep_cases"]:
            print(f"* {g['title']} ({g['date_decided']} | {_format_eur(g['fine_eur'])})")
            print(f"  Facts:   {g['facts'][:220]}...")
            print(f"  Holding: {g['holding'][:220]}...")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="gdpr",
        description="Local GDPR enforcement corpus & hybrid fact-pattern precedent checker.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sync_p = sub.add_parser("sync", help="Download EnforcementTracker + GDPRhub decisions locally and build SQLite index.")
    sync_p.add_argument("--skip-gdprhub", action="store_true", help="Only sync EnforcementTracker.")
    sync_p.add_argument("--gdprhub-limit", type=int, default=6, help="Sample limit per GDPRhub category.")

    sub.add_parser("build-index", help="Rebuild local SQLite + FTS5 index offline from saved JSONL files.")

    check_p = sub.add_parser("check", help="Check a company activity/fact pattern against prior GDPR enforcement.")
    check_p.add_argument("query", help="Plain-English description of the company activity or fact pattern.")
    check_p.add_argument("--sector", default=None, help="Optional sector substring filter.")
    check_p.add_argument("--country", default=None, help="Optional country substring filter.")
    check_p.add_argument("--top", type=int, default=10, help="Number of top precedents to return.")
    check_p.add_argument("--json", action="store_true", help="Emit full structured JSON output.")

    art_p = sub.add_parser("article", help="Lookup enforcement decisions and fine stats by GDPR article.")
    art_p.add_argument("article", help="Article identifier, e.g. 'Art. 32' or 'Art. 6(1)(a)'.")
    art_p.add_argument("--country", default=None, help="Optional country filter.")
    art_p.add_argument("--top", type=int, default=10, help="Number of top cases to return.")
    art_p.add_argument("--json", action="store_true", help="Emit full structured JSON output.")

    case_p = sub.add_parser("case", help="Fetch a single decision by ETid (e.g., ETid-1900).")
    case_p.add_argument("etid", help="EnforcementTracker ID.")

    stats_p = sub.add_parser("stats", help="Display summary statistics for the local GDPR enforcement corpus.")
    stats_p.add_argument("--json", action="store_true", help="Emit JSON output.")

    args = parser.parse_args(argv)

    if args.cmd == "sync":
        et_res = sync_enforcement_tracker(DEFAULT_TRACKER_JSONL)
        print(f"Synced EnforcementTracker: {et_res}")
        if not args.skip_gdprhub:
            gh_res = sync_gdprhub_samples(DEFAULT_GDPRHUB_JSONL, limit_per_cat=args.gdprhub_limit)
            print(f"Synced GDPRhub samples: {gh_res}")
        idx_res = build_sqlite_index(DEFAULT_TRACKER_JSONL, DEFAULT_GDPRHUB_JSONL, DEFAULT_DB_PATH)
        print(f"Built SQLite FTS5 index: {idx_res}")
        return 0

    if args.cmd == "build-index":
        idx_res = build_sqlite_index(DEFAULT_TRACKER_JSONL, DEFAULT_GDPRHUB_JSONL, DEFAULT_DB_PATH)
        print(json.dumps(idx_res, indent=2))
        return 0

    if args.cmd == "check":
        res = check_fact_pattern(
            args.query,
            db_path=DEFAULT_DB_PATH,
            sector=args.sector,
            country=args.country,
            top_k=args.top,
        )
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            _print_check_report(res)
        return 0

    if args.cmd == "article":
        res = lookup_article(args.article, db_path=DEFAULT_DB_PATH, country=args.country, top_k=args.top)
        print(json.dumps(res, indent=2) if args.json else json.dumps(res, indent=2))
        return 0

    if args.cmd == "case":
        rec = get_case(args.etid, db_path=DEFAULT_DB_PATH)
        if rec is None:
            print(f"Case '{args.etid}' not found.", file=sys.stderr)
            return 1
        print(json.dumps(rec, indent=2))
        return 0

    if args.cmd == "stats":
        res = corpus_stats(db_path=DEFAULT_DB_PATH)
        print(json.dumps(res, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
