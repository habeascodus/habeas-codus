"""Fetch and normalize local copies of GDPR Enforcement Tracker and GDPRhub decisions."""

from __future__ import annotations

import html as html_lib
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from gdpr.taxonomy import extract_conduct_tags, normalize_articles

USER_AGENT = "habeas-codus-research/1.0 (https://github.com/habeascodus/habeas-codus)"
ENFORCEMENT_TRACKER_URL = "https://www.enforcementtracker.com/"
ENFORCEMENT_SEARCH_INDEX_URL = "https://www.enforcementtracker.com/dist/search-index.json"
GDPRHUB_API_URL = "https://gdprhub.eu/api.php"

DEFAULT_GDPRHUB_CATEGORIES = [
    "Category:Article_32(1)_GDPR",
    "Category:Article_6(1)(a)_GDPR",
    "Category:Article_17_GDPR",
    "Category:Article_44_GDPR",
    "Category:Article_9(1)_GDPR",
]


def _fetch_text(url: str, timeout: float = 30.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _extract_embedded_cases(page_html: str) -> list[dict[str, Any]]:
    """Extract the embedded JSON case array inside EnforcementTracker's HTML."""
    for match in re.finditer(r"<script[^>]*>(.*?)</script>", page_html, re.DOTALL):
        script_body = match.group(1).strip()
        start = script_body.find('[{"e":')
        if start == -1:
            continue
        decoder = json.JSONDecoder()
        records, _ = decoder.raw_decode(script_body, start)
        if isinstance(records, list) and records:
            return records
    raise RuntimeError("Could not locate embedded EnforcementTracker JSON dataset in HTML.")


def _parse_year(date_str: str | None) -> int | None:
    if not date_str:
        return None
    m = re.match(r"^(\d{4})", str(date_str).strip())
    return int(m.group(1)) if m else None


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    return html_lib.unescape(str(value)).strip()


def sync_enforcement_tracker(output_jsonl: Path) -> dict[str, Any]:
    """Download all GDPR Enforcement Tracker entries and keyword summaries to JSONL."""
    page_html = _fetch_text(ENFORCEMENT_TRACKER_URL, timeout=45.0)
    raw_cases = _extract_embedded_cases(page_html)

    search_index_raw = _fetch_text(ENFORCEMENT_SEARCH_INDEX_URL, timeout=30.0)
    search_index: dict[str, str] = json.loads(search_index_raw)

    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    normalized_rows: list[dict[str, Any]] = []

    for row in raw_cases:
        etid_num = int(row["e"])
        etid = f"ETid-{etid_num}"
        raw_articles = _clean_text(row.get("r"))
        articles = normalize_articles(raw_articles)
        violation_type = _clean_text(row.get("t"))
        summary_keywords = _clean_text(search_index.get(str(etid_num), ""))
        controller = _clean_text(row.get("p"))
        sector = _clean_text(row.get("s"))
        country = _clean_text(row.get("C") or row.get("c"))
        authority = _clean_text(row.get("a"))
        date_str = _clean_text(row.get("d"))
        fine_val = row.get("f")
        fine_eur: int | None
        try:
            fine_eur = int(round(float(fine_val))) if fine_val is not None else None
        except (TypeError, ValueError):
            fine_eur = None

        combined_text = " ".join([controller, sector, violation_type, summary_keywords])
        conduct_tags = extract_conduct_tags(
            combined_text, violation_type=violation_type, articles=articles
        )

        normalized_rows.append(
            {
                "etid": etid,
                "etid_num": etid_num,
                "country": country,
                "authority": authority,
                "date": date_str,
                "year": _parse_year(date_str),
                "fine_eur": fine_eur,
                "controller": controller,
                "sector": sector,
                "quoted_articles_raw": raw_articles,
                "articles": articles,
                "violation_type": violation_type,
                "summary_keywords": summary_keywords,
                "conduct_tags": conduct_tags,
                "source_url": f"https://www.enforcementtracker.com/{etid}",
            }
        )

    normalized_rows.sort(key=lambda r: r["etid_num"])
    with output_jsonl.open("w", encoding="utf-8") as fh:
        for item in normalized_rows:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")

    fined = sum(1 for r in normalized_rows if r["fine_eur"] is not None and r["fine_eur"] > 0)
    return {
        "total_records": len(normalized_rows),
        "fined_records": fined,
        "output_path": str(output_jsonl),
    }


def _strip_wiki_markup(text: str) -> str:
    text = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[https?://[^\s\]]+\s+([^\]]+)\]", r"\1", text)
    text = re.sub(r"'''?", "", text)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _parse_gdprhub_wikitext(title: str, wikitext: str) -> dict[str, Any]:
    fields: dict[str, str] = {}
    for line in wikitext.splitlines():
        if line.startswith("|") and "=" in line:
            k, v = line[1:].split("=", 1)
            fields[k.strip()] = v.strip()

    facts_match = re.search(
        r"===\s*Facts\s*===(.*?)(?:===\s*Holding|\Z)", wikitext, re.DOTALL | re.IGNORECASE
    )
    holding_match = re.search(
        r"===\s*Holding\s*===(.*?)(?:==\s*Comment|==\s*Further|\Z)",
        wikitext,
        re.DOTALL | re.IGNORECASE,
    )

    facts = _strip_wiki_markup(facts_match.group(1)) if facts_match else ""
    holding = _strip_wiki_markup(holding_match.group(1)) if holding_match else ""
    raw_arts = ", ".join(
        fields.get(f"GDPR_Article_{i}", "")
        for i in range(1, 6)
        if fields.get(f"GDPR_Article_{i}")
    )
    articles = normalize_articles(raw_arts)

    fine_raw = fields.get("Fine", "") or fields.get("Fine_EUR", "")
    fine_digits = re.sub(r"[^\d]", "", fine_raw.split(".")[0]) if fine_raw else ""
    fine_eur = int(fine_digits) if fine_digits else None

    return {
        "title": title,
        "page_url": f"https://gdprhub.eu/index.php?title={urllib.parse.quote(title.replace(' ', '_'))}",
        "jurisdiction": fields.get("Jurisdiction", ""),
        "authority": fields.get("DPA_Abbrevation") or fields.get("Court_Abbrevation") or "",
        "case_number": fields.get("Case_Number_Name", ""),
        "date_decided": fields.get("Date_Decided", ""),
        "fine_eur": fine_eur,
        "articles": articles,
        "quoted_articles_raw": raw_arts,
        "facts": facts[:2000],
        "holding": holding[:2000],
        "source_url": fields.get("Original_Source_Link_1", ""),
        "conduct_tags": extract_conduct_tags(f"{facts} {holding}", articles=articles),
    }


def sync_gdprhub_samples(
    output_jsonl: Path,
    categories: list[str] | None = None,
    limit_per_cat: int = 6,
) -> dict[str, Any]:
    """Fetch structured decision summaries (Facts + Holding) from GDPRhub's MediaWiki API."""
    cats = categories or DEFAULT_GDPRHUB_CATEGORIES
    seen_titles: set[str] = set()
    titles_to_fetch: list[str] = []

    for cat in cats:
        params = urllib.parse.urlencode(
            {
                "action": "query",
                "list": "categorymembers",
                "cmtitle": cat,
                "cmlimit": str(limit_per_cat),
                "format": "json",
            }
        )
        data = json.loads(_fetch_text(f"{GDPRHUB_API_URL}?{params}", timeout=20.0))
        for item in data.get("query", {}).get("categorymembers", []):
            title = item.get("title", "")
            if title and not title.startswith("Category:") and title not in seen_titles:
                seen_titles.add(title)
                titles_to_fetch.append(title)
        time.sleep(0.15)

    parsed_rows: list[dict[str, Any]] = []
    # Fetch in small batches of 10 titles per MediaWiki query
    for i in range(0, len(titles_to_fetch), 10):
        batch = titles_to_fetch[i : i + 10]
        params = urllib.parse.urlencode(
            {
                "action": "query",
                "titles": "|".join(batch),
                "prop": "revisions",
                "rvprop": "content",
                "rvslots": "main",
                "format": "json",
            }
        )
        resp = json.loads(_fetch_text(f"{GDPRHUB_API_URL}?{params}", timeout=30.0))
        for page in resp.get("query", {}).get("pages", {}).values():
            revs = page.get("revisions", [])
            if not revs:
                continue
            wikitext = revs[0].get("slots", {}).get("main", {}).get("*", "")
            if not wikitext:
                continue
            parsed_rows.append(_parse_gdprhub_wikitext(page.get("title", ""), wikitext))
        time.sleep(0.15)

    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with output_jsonl.open("w", encoding="utf-8") as fh:
        for row in parsed_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    return {"total_gdprhub_cases": len(parsed_rows), "output_path": str(output_jsonl)}
