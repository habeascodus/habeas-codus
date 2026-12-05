"""SQLite + FTS5 storage and index builder for local GDPR enforcement datasets."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from gdpr.taxonomy import extract_conduct_tags

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "gdpr"
DEFAULT_TRACKER_JSONL = DATA_DIR / "enforcement_tracker.jsonl"
DEFAULT_GDPRHUB_JSONL = DATA_DIR / "gdprhub_samples.jsonl"
DEFAULT_DB_PATH = DATA_DIR / "gdpr_enforcement.sqlite"


def build_sqlite_index(
    tracker_jsonl: Path = DEFAULT_TRACKER_JSONL,
    gdprhub_jsonl: Path = DEFAULT_GDPRHUB_JSONL,
    db_path: Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Deterministically build SQLite relational tables + FTS5 full-text index from local JSONL."""
    if not tracker_jsonl.exists():
        raise FileNotFoundError(
            f"Missing local corpus {tracker_jsonl}. Run `python3 -m gdpr sync` first."
        )

    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(
            """
            PRAGMA journal_mode = WAL;
            PRAGMA synchronous = NORMAL;

            CREATE TABLE decisions (
                etid TEXT PRIMARY KEY,
                etid_num INTEGER NOT NULL,
                country TEXT NOT NULL,
                authority TEXT NOT NULL,
                date TEXT NOT NULL,
                year INTEGER,
                fine_eur INTEGER,
                controller TEXT NOT NULL,
                sector TEXT NOT NULL,
                quoted_articles_raw TEXT NOT NULL,
                articles_json TEXT NOT NULL,
                violation_type TEXT NOT NULL,
                summary_keywords TEXT NOT NULL,
                conduct_tags_json TEXT NOT NULL,
                source_url TEXT NOT NULL
            );

            CREATE TABLE decision_articles (
                etid TEXT NOT NULL,
                article TEXT NOT NULL,
                PRIMARY KEY (etid, article)
            );
            CREATE INDEX idx_decision_articles_article ON decision_articles(article);

            CREATE TABLE decision_tags (
                etid TEXT NOT NULL,
                tag TEXT NOT NULL,
                PRIMARY KEY (etid, tag)
            );
            CREATE INDEX idx_decision_tags_tag ON decision_tags(tag);

            CREATE VIRTUAL TABLE decisions_fts USING fts5(
                etid UNINDEXED,
                controller,
                sector,
                violation_type,
                quoted_articles_raw,
                summary_keywords,
                conduct_tags_text,
                tokenize='porter unicode61'
            );

            CREATE TABLE gdprhub_cases (
                title TEXT PRIMARY KEY,
                page_url TEXT NOT NULL,
                jurisdiction TEXT NOT NULL,
                authority TEXT NOT NULL,
                case_number TEXT NOT NULL,
                date_decided TEXT NOT NULL,
                fine_eur INTEGER,
                articles_json TEXT NOT NULL,
                quoted_articles_raw TEXT NOT NULL,
                facts TEXT NOT NULL,
                holding TEXT NOT NULL,
                source_url TEXT NOT NULL,
                conduct_tags_json TEXT NOT NULL
            );

            CREATE VIRTUAL TABLE gdprhub_fts USING fts5(
                title UNINDEXED,
                jurisdiction,
                authority,
                quoted_articles_raw,
                facts,
                holding,
                tokenize='porter unicode61'
            );
            """
        )

        decision_count = 0
        article_rows: list[tuple[str, str]] = []
        tag_rows: list[tuple[str, str]] = []
        fts_rows: list[tuple[str, str, str, str, str, str, str]] = []

        with tracker_jsonl.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                etid = rec["etid"]
                articles = rec.get("articles", [])
                tags = extract_conduct_tags(
                    " ".join(
                        [
                            rec.get("controller", ""),
                            rec.get("sector", ""),
                            rec.get("violation_type", ""),
                            rec.get("summary_keywords", ""),
                        ]
                    ),
                    violation_type=rec.get("violation_type", ""),
                    articles=articles,
                )
                conn.execute(
                    """
                    INSERT INTO decisions (
                        etid, etid_num, country, authority, date, year, fine_eur,
                        controller, sector, quoted_articles_raw, articles_json,
                        violation_type, summary_keywords, conduct_tags_json, source_url
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        etid,
                        rec["etid_num"],
                        rec.get("country", ""),
                        rec.get("authority", ""),
                        rec.get("date", ""),
                        rec.get("year"),
                        rec.get("fine_eur"),
                        rec.get("controller", ""),
                        rec.get("sector", ""),
                        rec.get("quoted_articles_raw", ""),
                        json.dumps(articles),
                        rec.get("violation_type", ""),
                        rec.get("summary_keywords", ""),
                        json.dumps(tags),
                        rec.get("source_url", ""),
                    ),
                )
                for art in articles:
                    article_rows.append((etid, art))
                for tag in tags:
                    tag_rows.append((etid, tag))
                fts_rows.append(
                    (
                        etid,
                        rec.get("controller", ""),
                        rec.get("sector", ""),
                        rec.get("violation_type", ""),
                        rec.get("quoted_articles_raw", ""),
                        rec.get("summary_keywords", ""),
                        " ".join(t.replace("_", " ") for t in tags),
                    )
                )
                decision_count += 1

        conn.executemany(
            "INSERT OR IGNORE INTO decision_articles (etid, article) VALUES (?, ?)",
            article_rows,
        )
        conn.executemany(
            "INSERT OR IGNORE INTO decision_tags (etid, tag) VALUES (?, ?)",
            tag_rows,
        )
        conn.executemany(
            """
            INSERT INTO decisions_fts (
                etid, controller, sector, violation_type,
                quoted_articles_raw, summary_keywords, conduct_tags_text
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            fts_rows,
        )

        gdprhub_count = 0
        if gdprhub_jsonl.exists():
            with gdprhub_jsonl.open("r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    g = json.loads(line)
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO gdprhub_cases (
                            title, page_url, jurisdiction, authority, case_number,
                            date_decided, fine_eur, articles_json, quoted_articles_raw,
                            facts, holding, source_url, conduct_tags_json
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            g["title"],
                            g.get("page_url", ""),
                            g.get("jurisdiction", ""),
                            g.get("authority", ""),
                            g.get("case_number", ""),
                            g.get("date_decided", ""),
                            g.get("fine_eur"),
                            json.dumps(g.get("articles", [])),
                            g.get("quoted_articles_raw", ""),
                            g.get("facts", ""),
                            g.get("holding", ""),
                            g.get("source_url", ""),
                            json.dumps(g.get("conduct_tags", [])),
                        ),
                    )
                    conn.execute(
                        """
                        INSERT INTO gdprhub_fts (
                            title, jurisdiction, authority, quoted_articles_raw, facts, holding
                        ) VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            g["title"],
                            g.get("jurisdiction", ""),
                            g.get("authority", ""),
                            g.get("quoted_articles_raw", ""),
                            g.get("facts", ""),
                            g.get("holding", ""),
                        ),
                    )
                    gdprhub_count += 1

        conn.commit()
    finally:
        conn.close()

    return {
        "decisions_indexed": decision_count,
        "article_links": len(article_rows),
        "conduct_tag_links": len(tag_rows),
        "gdprhub_cases_indexed": gdprhub_count,
        "db_path": str(db_path),
    }


def ensure_db(db_path: Path = DEFAULT_DB_PATH) -> Path:
    """Auto-build the local SQLite index from saved JSONL snapshots if missing."""
    if not db_path.exists():
        build_sqlite_index(db_path=db_path)
    return db_path
