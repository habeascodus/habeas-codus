"""Multi-channel hybrid GDPR fact-pattern matcher with RRF fusion and full-cohort stats."""

from __future__ import annotations

import json
import math
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any

from gdpr.store import DEFAULT_DB_PATH, ensure_db
from gdpr.taxonomy import decompose_fact_pattern, normalize_article_query

RRF_K = 60


def _percentile(sorted_vals: list[int], pct: float) -> int | None:
    if not sorted_vals:
        return None
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    idx = (len(sorted_vals) - 1) * pct
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return sorted_vals[lo]
    frac = idx - lo
    return int(round(sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac))


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "etid": row["etid"],
        "etid_num": row["etid_num"],
        "date": row["date"],
        "year": row["year"],
        "country": row["country"],
        "authority": row["authority"],
        "controller": row["controller"],
        "sector": row["sector"],
        "fine_eur": row["fine_eur"],
        "quoted_articles_raw": row["quoted_articles_raw"],
        "articles": json.loads(row["articles_json"]),
        "violation_type": row["violation_type"],
        "summary_keywords": row["summary_keywords"],
        "conduct_tags": json.loads(row["conduct_tags_json"]),
        "source_url": row["source_url"],
    }


def _compute_cohort_stats(
    conn: sqlite3.Connection,
    conduct_tags: list[str],
    articles: list[str],
    country: str | None = None,
    sector: str | None = None,
) -> dict[str, Any]:
    """Compute empirical penalty & article distributions across the full matching cohort."""
    where_clauses: list[str] = []
    params: list[Any] = []

    if conduct_tags:
        placeholders = ",".join("?" for _ in conduct_tags[:2])
        where_clauses.append(
            f"d.etid IN (SELECT DISTINCT etid FROM decision_tags WHERE tag IN ({placeholders}))"
        )
        params.extend(conduct_tags[:2])
    elif articles:
        placeholders = ",".join("?" for _ in articles[:3])
        where_clauses.append(
            f"d.etid IN (SELECT DISTINCT etid FROM decision_articles WHERE article IN ({placeholders}))"
        )
        params.extend(articles[:3])

    if country:
        where_clauses.append("LOWER(d.country) LIKE ?")
        params.append(f"%{country.lower()}%")
    if sector:
        where_clauses.append("LOWER(d.sector) LIKE ?")
        params.append(f"%{sector.lower()}%")

    where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
    rows = conn.execute(
        f"""
        SELECT d.fine_eur, d.country, d.authority, d.sector, d.articles_json
        FROM decisions d
        {where_sql}
        """,
        params,
    ).fetchall()

    fines = sorted(r["fine_eur"] for r in rows if r["fine_eur"] is not None and r["fine_eur"] > 0)
    art_counter: Counter[str] = Counter()
    auth_counter: Counter[str] = Counter()
    sector_counter: Counter[str] = Counter()

    for r in rows:
        for art in json.loads(r["articles_json"]):
            # Keep concise article labels for distribution summary
            if "(" not in art or art.count("(") <= 1:
                art_counter[art] += 1
        if r["authority"]:
            auth_counter[r["authority"]] += 1
        if r["sector"]:
            sector_counter[r["sector"]] += 1

    return {
        "cohort_scope": conduct_tags[:2] if conduct_tags else articles[:3],
        "cohort_size": len(rows),
        "fined_count": len(fines),
        "non_monetary_or_undisclosed_count": len(rows) - len(fines),
        "min_fine_eur": fines[0] if fines else None,
        "median_fine_eur": _percentile(fines, 0.50),
        "p75_fine_eur": _percentile(fines, 0.75),
        "max_fine_eur": fines[-1] if fines else None,
        "top_articles": [{"article": a, "count": c} for a, c in art_counter.most_common(6)],
        "top_authorities": [{"authority": a, "count": c} for a, c in auth_counter.most_common(5)],
        "top_sectors": [{"sector": s, "count": c} for s, c in sector_counter.most_common(5)],
    }


def _match_gdprhub(
    conn: sqlite3.Connection,
    keywords: list[str],
    conduct_tags: list[str],
    limit: int = 3,
) -> list[dict[str, Any]]:
    """Retrieve matching GDPRhub decisions containing detailed Facts and Holdings."""
    if not keywords and not conduct_tags:
        return []
    rows: list[sqlite3.Row] = []
    if keywords:
        fts_query = " OR ".join(keywords[:10])
        rows = conn.execute(
            """
            SELECT g.*, bm25(gdprhub_fts) AS bm25_score
            FROM gdprhub_fts f
            JOIN gdprhub_cases g ON g.title = f.title
            WHERE gdprhub_fts MATCH ?
            ORDER BY bm25_score ASC
            LIMIT ?
            """,
            (fts_query, limit),
        ).fetchall()

    results: list[dict[str, Any]] = []
    for r in rows:
        results.append(
            {
                "title": r["title"],
                "jurisdiction": r["jurisdiction"],
                "authority": r["authority"],
                "case_number": r["case_number"],
                "date_decided": r["date_decided"],
                "fine_eur": r["fine_eur"],
                "articles": json.loads(r["articles_json"]),
                "facts": r["facts"],
                "holding": r["holding"],
                "page_url": r["page_url"],
                "source_url": r["source_url"],
            }
        )
    return results


def _build_distinguishing_checklist(analysis: dict[str, Any]) -> list[str]:
    checklist = [
        "Art. 83(2)(a) Nature, gravity & duration: Number of affected data subjects, volume of records, and whether processing is ongoing.",
        "Art. 83(2)(b) Intent vs. negligence: Whether leadership ignored prior DPO/counsel warnings or failed basic industry hygiene.",
        "Art. 83(2)(c)-(f) Mitigation & cooperation: Promptness of remediation, voluntary breach notification (<72h), and DPA cooperation.",
        "Art. 83(2)(g) Data sensitivity: Whether Art. 9 special-category data (health, biometrics) or Art. 8 minors' data is involved.",
        "Art. 83(2)(k) Aggravating financial benefit: Whether the unlawful processing directly generated ad/monetization revenue.",
    ]
    if "automated_decision_or_ai_training" in analysis.get("risk_signals", []):
        checklist.append(
            "AI/Profiling Check (Art. 5(1)(a), 6, 14, 22, 35): Verify whether a DPIA was completed, whether Art. 14 notice was given for indirect scraping, and whether individuals can contest automated decisions."
        )
    if "cross_border_transfer_chapter_v" in analysis.get("risk_signals", []):
        checklist.append(
            "Transfer Check (Chapter V): Confirm valid adequacy decision (e.g., EU-US DPF) or updated SCCs + Transfer Impact Assessment."
        )
    return checklist


def check_fact_pattern(
    query: str,
    db_path: Path = DEFAULT_DB_PATH,
    sector: str | None = None,
    country: str | None = None,
    top_k: int = 10,
) -> dict[str, Any]:
    """Run 3-channel hybrid search (Tags + Articles + BM25 FTS5) with RRF & cohort stats."""
    db_path = ensure_db(db_path)
    analysis = decompose_fact_pattern(query)

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        filter_clauses: list[str] = []
        filter_params: list[Any] = []
        if country:
            filter_clauses.append("LOWER(d.country) LIKE ?")
            filter_params.append(f"%{country.lower()}%")
        if sector:
            filter_clauses.append("LOWER(d.sector) LIKE ?")
            filter_params.append(f"%{sector.lower()}%")
        extra_where = (" AND " + " AND ".join(filter_clauses)) if filter_clauses else ""

        # Channel 1: Structured Conduct Tag Match
        tag_ranks: dict[str, int] = {}
        tags = analysis["conduct_tags"]
        if tags:
            ph = ",".join("?" for _ in tags)
            tag_rows = conn.execute(
                f"""
                SELECT d.etid, COUNT(*) AS tag_hits,
                       CASE WHEN d.fine_eur IS NOT NULL AND d.fine_eur > 0 THEN 1 ELSE 0 END AS has_fine
                FROM decision_tags dt
                JOIN decisions d ON d.etid = dt.etid
                WHERE dt.tag IN ({ph}) {extra_where}
                GROUP BY d.etid
                ORDER BY tag_hits DESC, has_fine DESC, COALESCE(d.year, 0) DESC, d.etid_num DESC
                LIMIT 200
                """,
                [*tags, *filter_params],
            ).fetchall()
            for rank, row in enumerate(tag_rows, start=1):
                tag_ranks[row["etid"]] = rank

        # Channel 2: Normalized GDPR Article Match
        art_ranks: dict[str, int] = {}
        arts = analysis["likely_articles"]
        if arts:
            ph = ",".join("?" for _ in arts)
            art_rows = conn.execute(
                f"""
                SELECT d.etid, COUNT(*) AS art_hits,
                       CASE WHEN d.fine_eur IS NOT NULL AND d.fine_eur > 0 THEN 1 ELSE 0 END AS has_fine
                FROM decision_articles da
                JOIN decisions d ON d.etid = da.etid
                WHERE da.article IN ({ph}) {extra_where}
                GROUP BY d.etid
                ORDER BY art_hits DESC, has_fine DESC, COALESCE(d.year, 0) DESC, d.etid_num DESC
                LIMIT 200
                """,
                [*arts, *filter_params],
            ).fetchall()
            for rank, row in enumerate(art_rows, start=1):
                art_ranks[row["etid"]] = rank

        # Channel 3: BM25 Full-Text Search over whole unchunked cases
        fts_ranks: dict[str, int] = {}
        kws = analysis["fts_keywords"]
        if kws:
            fts_query = " OR ".join(kws)
            fts_rows = conn.execute(
                f"""
                SELECT d.etid, bm25(decisions_fts) AS bm25_score
                FROM decisions_fts f
                JOIN decisions d ON d.etid = f.etid
                WHERE decisions_fts MATCH ? {extra_where}
                ORDER BY bm25_score ASC
                LIMIT 200
                """,
                [fts_query, *filter_params],
            ).fetchall()
            for rank, row in enumerate(fts_rows, start=1):
                fts_ranks[row["etid"]] = rank

        candidate_ids = set(tag_ranks) | set(art_ranks) | set(fts_ranks)
        scored: list[tuple[float, str]] = []

        if candidate_ids:
            ph = ",".join("?" for _ in candidate_ids)
            meta_rows = conn.execute(
                f"SELECT * FROM decisions WHERE etid IN ({ph})",
                list(candidate_ids),
            ).fetchall()
            by_etid = {r["etid"]: r for r in meta_rows}

            for etid, row in by_etid.items():
                rrf = 0.0
                if etid in tag_ranks:
                    rrf += 1.4 / (RRF_K + tag_ranks[etid])
                if etid in art_ranks:
                    rrf += 1.0 / (RRF_K + art_ranks[etid])
                if etid in fts_ranks:
                    rrf += 1.3 / (RRF_K + fts_ranks[etid])

                # Mild tie-breakers for fined and recent decisions
                if row["fine_eur"] is not None and row["fine_eur"] > 0:
                    rrf += 0.002
                if (row["year"] or 0) >= 2023:
                    rrf += 0.001
                scored.append((rrf, etid))

            scored.sort(key=lambda item: -item[0])
            top_etids = scored[:top_k]
            top_precedents: list[dict[str, Any]] = []
            tag_set = set(tags)
            for score, etid in top_etids:
                rec = _row_to_dict(by_etid[etid])
                rec["rrf_score"] = round(score, 5)
                rec["matched_tags"] = [t for t in rec["conduct_tags"] if t in tag_set]
                rec["channel_ranks"] = {
                    "conduct_tag": tag_ranks.get(etid),
                    "article": art_ranks.get(etid),
                    "bm25_fts": fts_ranks.get(etid),
                }
                top_precedents.append(rec)
        else:
            top_precedents = []

        cohort_stats = _compute_cohort_stats(
            conn,
            conduct_tags=tags,
            articles=arts,
            country=country,
            sector=sector,
        )
        gdprhub_matches = _match_gdprhub(
            conn,
            keywords=kws,
            conduct_tags=tags,
            limit=3,
        )
    finally:
        conn.close()

    return {
        "query": query,
        "filters": {"country": country, "sector": sector},
        "query_analysis": analysis,
        "cohort_statistics": cohort_stats,
        "top_precedents": top_precedents,
        "gdprhub_deep_cases": gdprhub_matches,
        "distinguishing_checklist": _build_distinguishing_checklist(analysis),
    }


def lookup_article(
    article: str,
    db_path: Path = DEFAULT_DB_PATH,
    country: str | None = None,
    top_k: int = 10,
) -> dict[str, Any]:
    """Look up enforcement decisions and empirical fine stats for a specific GDPR article."""
    db_path = ensure_db(db_path)
    norm = normalize_article_query(article)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        where_extra = "AND LOWER(d.country) LIKE ?" if country else ""
        params: list[Any] = [norm]
        if country:
            params.append(f"%{country.lower()}%")

        all_rows = conn.execute(
            f"""
            SELECT d.*
            FROM decision_articles da
            JOIN decisions d ON d.etid = da.etid
            WHERE da.article = ? {where_extra}
            ORDER BY COALESCE(d.fine_eur, -1) DESC, COALESCE(d.year, 0) DESC, d.etid_num DESC
            """,
            params,
        ).fetchall()

        fines = sorted(r["fine_eur"] for r in all_rows if r["fine_eur"] is not None and r["fine_eur"] > 0)
        top_cases = [_row_to_dict(r) for r in all_rows[:top_k]]
    finally:
        conn.close()

    return {
        "article_query": article,
        "normalized_article": norm,
        "country_filter": country,
        "total_matching_decisions": len(all_rows),
        "fined_count": len(fines),
        "median_fine_eur": _percentile(fines, 0.50),
        "p75_fine_eur": _percentile(fines, 0.75),
        "max_fine_eur": fines[-1] if fines else None,
        "top_cases": top_cases,
    }


def get_case(etid: str, db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any] | None:
    """Retrieve a single EnforcementTracker record by ETid (e.g., 'ETid-2345' or '2345')."""
    db_path = ensure_db(db_path)
    clean_id = etid.strip()
    if clean_id.isdigit():
        clean_id = f"ETid-{clean_id}"
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute("SELECT * FROM decisions WHERE UPPER(etid) = UPPER(?)", (clean_id,)).fetchone()
        return _row_to_dict(row) if row else None
    finally:
        conn.close()


def corpus_stats(db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    """Return summary counts and top violations/articles across the local GDPR corpus."""
    db_path = ensure_db(db_path)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        total = conn.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]
        fined = conn.execute("SELECT COUNT(*) FROM decisions WHERE fine_eur IS NOT NULL AND fine_eur > 0").fetchone()[0]
        sum_eur = conn.execute("SELECT COALESCE(SUM(fine_eur), 0) FROM decisions WHERE fine_eur > 0").fetchone()[0]
        hub_count = conn.execute("SELECT COUNT(*) FROM gdprhub_cases").fetchone()[0]
        top_countries = conn.execute(
            "SELECT country, COUNT(*) AS cnt FROM decisions GROUP BY country ORDER BY cnt DESC LIMIT 10"
        ).fetchall()
        top_tags = conn.execute(
            "SELECT tag, COUNT(*) AS cnt FROM decision_tags GROUP BY tag ORDER BY cnt DESC LIMIT 14"
        ).fetchall()
        top_articles = conn.execute(
            """
            SELECT article, COUNT(*) AS cnt
            FROM decision_articles
            WHERE article NOT LIKE '%(%'
            GROUP BY article
            ORDER BY cnt DESC
            LIMIT 12
            """
        ).fetchall()
    finally:
        conn.close()

    return {
        "total_decisions": total,
        "fined_decisions": fined,
        "total_fines_eur": sum_eur,
        "gdprhub_deep_cases": hub_count,
        "top_countries": [{"country": r["country"], "count": r["cnt"]} for r in top_countries],
        "top_conduct_tags": [{"tag": r["tag"], "count": r["cnt"]} for r in top_tags],
        "top_parent_articles": [{"article": r["article"], "count": r["cnt"]} for r in top_articles],
    }
