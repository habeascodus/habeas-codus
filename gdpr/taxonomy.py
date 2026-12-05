"""GDPR article normalization, 14 corporate conduct patterns, and query facet decomposition."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ConductPattern:
    tag: str
    label: str
    description: str
    articles: tuple[str, ...]
    keywords: tuple[str, ...]


CONDUCT_PATTERNS: tuple[ConductPattern, ...] = (
    ConductPattern(
        tag="data_breach_inadequate_security",
        label="Data Breach & Inadequate Technical/Organizational Security",
        description="Ransomware, unencrypted databases, misconfigured cloud buckets, weak access controls, or delayed breach notification.",
        articles=("Art. 32", "Art. 33", "Art. 34", "Art. 5(1)(f)"),
        keywords=(
            "breach",
            "ransomware",
            "hack",
            "hacked",
            "unauthorized access",
            "unencrypted",
            "encryption",
            "password",
            "credential",
            "misconfigured",
            "bucket",
            "vulnerability",
            "sql injection",
            "phishing",
            "technical and organisational",
            "technical and organizational",
            "72 hours",
            "notification",
            "security measure",
            "leak",
            "exposed database",
            "cyberattack",
        ),
    ),
    ConductPattern(
        tag="marketing_without_consent",
        label="Direct Marketing Without Valid Consent or Opt-Out Respect",
        description="Unsolicited marketing emails, SMS, cold calls, telemarketing, or ignoring opt-out/objection requests.",
        articles=("Art. 6(1)(a)", "Art. 6", "Art. 21", "Art. 5(1)(a)"),
        keywords=(
            "marketing",
            "telemarketing",
            "unsolicited",
            "spam",
            "promotional",
            "newsletter",
            "advertising call",
            "cold call",
            "robocall",
            "sms",
            "opt-out",
            "opt out",
            "unsubscribe",
            "direct mail",
            "commercial communication",
        ),
    ),
    ConductPattern(
        tag="cookie_adtech_tracking",
        label="Cookies, AdTech, Dark Patterns & Consent Manipulation",
        description="Non-essential tracking cookies before consent, cookie walls, pre-ticked boxes, dark patterns, or programmatic ad-tech profiling.",
        articles=("Art. 6(1)(a)", "Art. 6", "Art. 7", "Art. 13", "Art. 5(1)(a)"),
        keywords=(
            "cookie",
            "cookies",
            "tracking",
            "pixel",
            "sdk",
            "adtech",
            "real-time bidding",
            "rtb",
            "behavioral advertising",
            "behavioural advertising",
            "dark pattern",
            "cookie wall",
            "pre-ticked",
            "banner",
            "consent management",
            "analytics",
            "fingerprinting",
        ),
    ),
    ConductPattern(
        tag="ai_profiling_scraping",
        label="AI Training, Web Scraping, Facial Recognition & Automated Profiling",
        description="Scraping public profiles/websites, training ML/AI models without lawful basis, credit/hiring scoring, or Art. 22 automated decisions.",
        articles=("Art. 5(1)(a)", "Art. 6", "Art. 9", "Art. 14", "Art. 22", "Art. 35"),
        keywords=(
            "scrape",
            "scraping",
            "scraped",
            "ai",
            "artificial intelligence",
            "machine learning",
            "model training",
            "train a model",
            "facial recognition",
            "clearview",
            "profiling",
            "automated decision",
            "algorithm",
            "hiring model",
            "credit scoring",
            "openai",
            "chatbot",
            "llm",
            "publicly available",
            "linkedin",
        ),
    ),
    ConductPattern(
        tag="cctv_video_surveillance",
        label="CCTV & Video Surveillance Overreach",
        description="Excessive CCTV filming of public streets, neighbors, employees, or missing surveillance signage.",
        articles=("Art. 5(1)(c)", "Art. 6(1)(f)", "Art. 6", "Art. 13"),
        keywords=(
            "cctv",
            "camera",
            "cameras",
            "video surveillance",
            "surveillance",
            "dashcam",
            "filming",
            "recording",
            "public space",
            "sidewalk",
            "doorbell",
            "video monitoring",
        ),
    ),
    ConductPattern(
        tag="employee_monitoring",
        label="Workplace & Employee Monitoring",
        description="GPS vehicle tracking, keylogging, reading employee emails/chats, workplace cameras, or unlawful HR processing.",
        articles=("Art. 5(1)(a)", "Art. 5(1)(c)", "Art. 6", "Art. 88", "Art. 13"),
        keywords=(
            "employee",
            "employees",
            "worker",
            "workers",
            "staff",
            "workplace",
            "hr",
            "gps",
            "geolocation",
            "keylogger",
            "email monitoring",
            "dismissal",
            "applicant",
            "candidate",
            "recruitment",
            "whistleblower",
        ),
    ),
    ConductPattern(
        tag="dsar_rights_failure",
        label="Data Subject Rights (DSAR, Erasure, Rectification) Failures",
        description="Ignoring or delaying access (Art. 15), erasure/deletion (Art. 17), rectification (Art. 16), or objection (Art. 21) requests.",
        articles=("Art. 12", "Art. 15", "Art. 16", "Art. 17", "Art. 21"),
        keywords=(
            "dsar",
            "access request",
            "right of access",
            "right to erasure",
            "right to be forgotten",
            "deletion request",
            "delete account",
            "delete data",
            "rectification",
            "data subject request",
            "one month",
            "30 days",
            "refused to delete",
            "ignored request",
            "fulfilment of data subject",
            "fulfillment of data subject",
        ),
    ),
    ConductPattern(
        tag="transparency_privacy_notice",
        label="Transparency & Privacy Notice Deficiencies",
        description="Missing, vague, or inaccessible privacy notices (Art. 13/14) or failing to disclose purposes, recipients, or retention.",
        articles=("Art. 12", "Art. 13", "Art. 14", "Art. 5(1)(a)"),
        keywords=(
            "privacy policy",
            "privacy notice",
            "information obligation",
            "information obligations",
            "transparency",
            "transparent",
            "did not inform",
            "without notifying",
            "failed to notify",
            "notice",
            "disclose",
            "disclosure obligation",
        ),
    ),
    ConductPattern(
        tag="cross_border_transfer",
        label="Cross-Border International Data Transfers",
        description="Transferring EEA personal data to third countries (e.g., US) without adequacy, valid SCCs, or Transfer Impact Assessments.",
        articles=("Art. 44", "Art. 45", "Art. 46", "Art. 49"),
        keywords=(
            "transfer",
            "cross-border",
            "third country",
            "united states",
            "us server",
            "sccs",
            "standard contractual clauses",
            "schrems",
            "adequacy",
            "chapter v",
            "overseas",
            "offshore",
            "google analytics",
        ),
    ),
    ConductPattern(
        tag="biometric_health_special_category",
        label="Special Category Data (Health, Biometrics, Religion, Politics)",
        description="Processing biometric identifiers (fingerprints/face), medical/patient records, or other Art. 9 data without explicit exception.",
        articles=("Art. 9", "Art. 35", "Art. 5(1)(a)"),
        keywords=(
            "biometric",
            "fingerprint",
            "iris",
            "voiceprint",
            "health",
            "medical",
            "patient",
            "hospital",
            "clinic",
            "diagnosis",
            "genetic",
            "special category",
            "sensitive data",
            "religious",
            "political",
            "sexual orientation",
            "trade union",
        ),
    ),
    ConductPattern(
        tag="childrens_data",
        label="Children's & Minors' Personal Data",
        description="Age verification failures, profiling minors, or collecting children's data without verifiable parental consent.",
        articles=("Art. 8", "Art. 5(1)(a)", "Art. 6", "Art. 12"),
        keywords=(
            "child",
            "children",
            "minor",
            "minors",
            "teen",
            "teenager",
            "youth",
            "student",
            "school",
            "parental consent",
            "age verification",
            "tiktok",
            "under 13",
            "under 16",
        ),
    ),
    ConductPattern(
        tag="unlawful_disclosure_sharing",
        label="Unlawful Disclosure, Sharing or Publication of Personal Data",
        description="Publishing personal data online, misdirected emails (CC vs BCC), or sharing customer records with third parties without basis.",
        articles=("Art. 5(1)(a)", "Art. 5(1)(f)", "Art. 6", "Art. 32"),
        keywords=(
            "bcc",
            "disclosed",
            "disclosure",
            "published",
            "publication",
            "shared with third",
            "sell data",
            "data broker",
            "monetize",
            "third party",
            "misdirected",
            "wrong recipient",
            "whatsapp",
        ),
    ),
    ConductPattern(
        tag="processor_dpa_contract",
        label="Vendor / Data Processor Governance & Art. 28 DPA Gaps",
        description="Engaging sub-processors or cloud vendors without a written Art. 28 Data Processing Agreement or documented instructions.",
        articles=("Art. 28", "Art. 29", "Art. 32"),
        keywords=(
            "processor",
            "sub-processor",
            "subprocessor",
            "data processing agreement",
            "processing agreement",
            "processor agreement",
            "vendor",
            "outsourcing",
            "joint controller",
            "art. 28",
            "article 28",
            "contractual instruction",
        ),
    ),
    ConductPattern(
        tag="excessive_retention_minimization",
        label="Data Minimization & Excessive Retention Violations",
        description="Collecting unnecessary ID copies/fields or retaining personal data longer than necessary without deletion schedules.",
        articles=("Art. 5(1)(c)", "Art. 5(1)(e)", "Art. 5"),
        keywords=(
            "retention",
            "retain",
            "indefinitely",
            "storage limitation",
            "data minimisation",
            "data minimization",
            "excessive data",
            "identity card",
            "id copy",
            "passport copy",
            "deletion schedule",
            "archived",
        ),
    ),
)

PATTERN_BY_TAG: dict[str, ConductPattern] = {p.tag: p for p in CONDUCT_PATTERNS}

_ART_TOKEN_RE = re.compile(
    r"Art(?:icle)?\.?\s*(\d{1,2})"
    r"(?:\s*\(\s*(\d{1,2})\s*\))?"
    r"(?:\s*\(?([a-z])\))?"
    r"(?:\s*\(\s*(i+|v|x)\s*\))?",
    re.IGNORECASE,
)

# Common English stopwords filtered out when generating FTS5 keywords.
_STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "could",
        "did", "do", "does", "for", "from", "had", "has", "have", "if", "in",
        "into", "is", "it", "its", "may", "might", "no", "not", "of", "on",
        "or", "our", "out", "should", "such", "that", "the", "their", "them",
        "then", "there", "these", "they", "this", "to", "us", "was", "we",
        "were", "what", "when", "where", "which", "who", "will", "with",
        "without", "would", "you", "your", "company", "business", "want",
        "wants", "activity", "check", "whether", "violate", "violation", "gdpr",
    }
)


def normalize_articles(raw: str) -> list[str]:
    """Parse raw GDPR article strings into canonical parent + sub-article identifiers.

    Example:
        "Art. 5 (1) a) GDPR, Art. 32 GDPR" ->
        ["Art. 5(1)(a)", "Art. 5(1)", "Art. 5", "Art. 32"]
    """
    if not raw:
        return []
    found: list[str] = []
    seen: set[str] = set()

    def _add(item: str) -> None:
        if item not in seen:
            seen.add(item)
            found.append(item)

    for match in _ART_TOKEN_RE.finditer(raw):
        art_num, para, letter, roman = match.groups()
        base = f"Art. {int(art_num)}"
        if para and letter and roman:
            _add(f"{base}({para})({letter.lower()})({roman.lower()})")
        if para and letter:
            _add(f"{base}({para})({letter.lower()})")
        if para:
            _add(f"{base}({para})")
        _add(base)
    return found


def normalize_article_query(query: str) -> str:
    """Normalize a single user article query like 'article 32(1)' -> 'Art. 32(1)'."""
    parsed = normalize_articles(query)
    if parsed:
        return parsed[0]
    digits = re.search(r"\b(\d{1,2})\b", query)
    if digits:
        return f"Art. {int(digits.group(1))}"
    return query.strip()


def extract_conduct_tags(
    text: str,
    violation_type: str = "",
    articles: list[str] | None = None,
) -> list[str]:
    """Infer structured corporate conduct tags from decision or fact-pattern text."""
    haystack = f" {text} {violation_type} ".lower()
    art_set = set(articles or [])
    matched: list[tuple[int, str]] = []

    for pattern in CONDUCT_PATTERNS:
        score = 0
        for kw in pattern.keywords:
            if " " in kw:
                if kw in haystack:
                    score += 3
            elif re.search(rf"\b{re.escape(kw)}\b", haystack):
                score += 2
        if art_set:
            art_overlap = len(art_set & set(pattern.articles))
            if art_overlap and score > 0:
                score += art_overlap
        if score >= 2:
            matched.append((score, pattern.tag))

    # Fallback inference from high-signal GDPR articles when text summaries are sparse
    if not matched and art_set:
        if "Art. 32" in art_set or "Art. 33" in art_set:
            matched.append((2, "data_breach_inadequate_security"))
        if "Art. 15" in art_set or "Art. 17" in art_set:
            matched.append((2, "dsar_rights_failure"))
        if "Art. 44" in art_set or "Art. 46" in art_set:
            matched.append((2, "cross_border_transfer"))
        if "Art. 9" in art_set:
            matched.append((2, "biometric_health_special_category"))
        if "Art. 8" in art_set:
            matched.append((2, "childrens_data"))
        if "Art. 28" in art_set:
            matched.append((2, "processor_dpa_contract"))
        if "Art. 13" in art_set or "Art. 14" in art_set:
            matched.append((1, "transparency_privacy_notice"))

    matched.sort(key=lambda pair: (-pair[0], pair[1]))
    return [tag for _, tag in matched]


def extract_fts_keywords(query: str, max_terms: int = 14) -> list[str]:
    """Sanitize arbitrary natural-language prose into safe SQLite FTS5 tokens."""
    tokens = re.findall(r"[a-zA-Z0-9]{2,}", query.lower())
    clean: list[str] = []
    seen: set[str] = set()
    for tok in tokens:
        if tok in _STOPWORDS or tok in {"and", "or", "not", "near"}:
            continue
        if tok not in seen:
            seen.add(tok)
            clean.append(tok)
        if len(clean) >= max_terms:
            break
    return clean


def decompose_fact_pattern(query: str) -> dict[str, Any]:
    """Decompose a user's business activity description into legal facets for hybrid search."""
    explicit_articles = normalize_articles(query)
    conduct_tags = extract_conduct_tags(query, articles=explicit_articles)

    inferred_articles: list[str] = []
    seen_art: set[str] = set()
    for art in explicit_articles:
        if art not in seen_art:
            seen_art.add(art)
            inferred_articles.append(art)
    for tag in conduct_tags[:4]:
        for art in PATTERN_BY_TAG[tag].articles:
            if art not in seen_art:
                seen_art.add(art)
                inferred_articles.append(art)

    lowered = query.lower()
    risk_signals: list[str] = []
    if any(w in lowered for w in ("child", "minor", "student", "under 16", "under 13")):
        risk_signals.append("involves_minors_art8")
    if any(w in lowered for w in ("health", "medical", "patient", "biometric", "fingerprint", "facial")):
        risk_signals.append("special_category_data_art9")
    if any(w in lowered for w in ("scrape", "ai", "model", "training", "automated", "profiling")):
        risk_signals.append("automated_decision_or_ai_training")
    if any(w in lowered for w in ("us ", "u.s.", "united states", "third country", "transfer", "offshore")):
        risk_signals.append("cross_border_transfer_chapter_v")
    if any(w in lowered for w in ("without notifying", "without consent", "no opt-out", "secretly", "hidden")):
        risk_signals.append("lack_of_transparency_or_consent")
    if any(w in lowered for w in ("breach", "ransomware", "unencrypted", "leak", "72 hours")):
        risk_signals.append("security_incident_art32_33")

    return {
        "conduct_tags": conduct_tags,
        "conduct_labels": [PATTERN_BY_TAG[t].label for t in conduct_tags],
        "likely_articles": inferred_articles,
        "explicit_articles": explicit_articles,
        "fts_keywords": extract_fts_keywords(query),
        "risk_signals": risk_signals,
    }
