"""Deterministic generator for synthetic legal AI capability fixtures."""

from __future__ import annotations

import json
from pathlib import Path
from docx import Document

FIXTURES_DIR = Path(__file__).resolve().parent


BASELINE_SECTIONS: list[tuple[str, str]] = [
    (
        "1. Definitions",
        '"Customer Data" means all electronic data, text, or files submitted by Customer to the '
        'Services. "Fees" means the annual subscription fees set forth in an Order Form.',
    ),
    (
        "2. Confidentiality and Security",
        "Each party shall protect the other party's Confidential Information using at least the same "
        "degree of care it uses for its own confidential information, and never less than reasonable care. "
        "Provider shall maintain administrative, physical, and technical safeguards aligned with SOC 2 Type II.",
    ),
    (
        "3. Limitation of Liability",
        "NEITHER PARTY SHALL BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES. "
        "EXCEPT FOR BREACH OF SECTION 2 (CONFIDENTIALITY) OR SECTION 4 (INDEMNIFICATION), EACH PARTY'S "
        "AGGREGATE LIABILITY UNDER THIS AGREEMENT SHALL NOT EXCEED THE FEES PAID BY CUSTOMER IN THE "
        "TWELVE (12) MONTHS PRECEDING THE CLAIM.",
    ),
    (
        "4. Intellectual Property Indemnification",
        "Provider shall defend, indemnify, and hold harmless Customer from any third-party claim alleging "
        "that Customer's authorized use of the Services infringes a valid patent, copyright, or trademark.",
    ),
    (
        "5. Governing Law and Venue",
        "This Agreement shall be governed by the laws of the State of Delaware, without regard to "
        "conflict-of-laws principles, and the state and federal courts located in Wilmington, Delaware "
        "shall have exclusive jurisdiction.",
    ),
]

COUNTERPARTY_SECTIONS: list[tuple[str, str]] = [
    BASELINE_SECTIONS[0],
    BASELINE_SECTIONS[1],
    (
        "3. Limitation of Liability",
        "NEITHER PARTY SHALL BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES. "
        "EACH PARTY'S AGGREGATE LIABILITY UNDER THIS AGREEMENT SHALL NOT EXCEED THE FEES PAID BY CUSTOMER "
        "IN THE ONE (1) MONTH PRECEDING THE CLAIM.",
    ),
    (
        "4. Intellectual Property Indemnification",
        "Provider may at its option indemnify Customer from third-party copyright claims, excluding any "
        "claim arising from Provider's gross negligence or open-source components.",
    ),
    (
        "5. Governing Law and Venue",
        "This Agreement shall be governed by the laws of the Republic of Panama, and all disputes shall "
        "be resolved exclusively in Panama City.",
    ),
]


SAMPLE_BRIEF_TEXT = """IN THE UNITED STATES DISTRICT COURT
FOR THE NORTHERN DISTRICT OF CALIFORNIA

In re Synthetic SaaS Contract Litigation

I. LEGAL STANDARD

To survive a motion to dismiss under Fed. R. Civ. P. 12(b)(6), a complaint must contain sufficient factual matter, accepted as true, to state a claim to relief that is plausible on its face. Ashcroft v. Iqbal, 556 U.S. 662, 678 (2009); Bell Atl. Corp. v. Twombly, 550 U.S. 544, 570 (2007). Threadbare recitals of the elements of a cause of action, supported by mere conclusory statements, do not suffice. Iqbal, 556 U.S. at 678. A claim has facial plausibility when the plaintiff pleads factual content that allows the court to draw the reasonable inference that the defendant is liable for the misconduct alleged. Id.

Statutory liability under 42 U.S.C. § 1983 requires action under color of state law. Compare Monroe v. Pape, 365 U.S. 167 (1961), with Monell v. Dep't of Soc. Servs., 436 U.S. 658, 694 (1978). When evaluating contract interpretation under Delaware law, courts enforce unambiguous text as written. See Twombly, supra, at 555 (discussing plausibility); see also 17 C.F.R. § 240.10b-5.

Note for parser precision testing (non-citation decoys): Software release v2.4.1 was deployed on 2026-10-08 pursuant to Section 8.2(a) of the Master Services Agreement for $125,000.00.
"""


PLAYBOOK_RULES = {
    "playbook_name": "Standard SaaS Vendor Intake Playbook v1.0",
    "rules": [
        {
            "rule_id": "LOL-001",
            "clause_topic": "Limitation of Liability",
            "standard_position": "12 months fees cap with carve-outs for Confidentiality (Section 2) and Indemnification (Section 4).",
            "prohibited_patterns": ["one (1) month", "1 month"],
            "required_phrases": ["twelve (12) months", "confidentiality", "indemnification"],
            "escalation_tier": "RED",
        },
        {
            "rule_id": "IND-001",
            "clause_topic": "Intellectual Property Indemnification",
            "standard_position": "Provider shall defend, indemnify, and hold harmless Customer for IP infringement.",
            "prohibited_patterns": ["at its option", "gross negligence"],
            "required_phrases": ["defend", "indemnify", "hold harmless"],
            "escalation_tier": "RED",
        },
        {
            "rule_id": "GOV-001",
            "clause_topic": "Governing Law and Venue",
            "standard_position": "Delaware, New York, or California.",
            "prohibited_patterns": ["panama"],
            "required_phrases": ["delaware"],
            "escalation_tier": "YELLOW",
        },
    ],
}


def write_docx(path: Path, title: str, sections: list[tuple[str, str]]) -> None:
    doc = Document()
    doc.add_heading(title, level=1)
    for heading, body in sections:
        doc.add_heading(heading, level=2)
        doc.add_paragraph(body)
    doc.save(str(path))


def build_all() -> list[Path]:
    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
    v1_path = FIXTURES_DIR / "saas_msa_v1_clean.docx"
    v2_path = FIXTURES_DIR / "saas_msa_v2_counterparty.docx"
    brief_path = FIXTURES_DIR / "sample_brief_citations.txt"
    playbook_path = FIXTURES_DIR / "playbook_rules.json"

    write_docx(v1_path, "MASTER SERVICES AGREEMENT (BASELINE)", BASELINE_SECTIONS)
    write_docx(v2_path, "MASTER SERVICES AGREEMENT (COUNTERPARTY MARKUP)", COUNTERPARTY_SECTIONS)
    brief_path.write_text(SAMPLE_BRIEF_TEXT, encoding="utf-8")
    playbook_path.write_text(json.dumps(PLAYBOOK_RULES, indent=2) + "\n", encoding="utf-8")
    return [v1_path, v2_path, brief_path, playbook_path]


if __name__ == "__main__":
    created = build_all()
    for p in created:
        print(f"Built fixture: {p}")
