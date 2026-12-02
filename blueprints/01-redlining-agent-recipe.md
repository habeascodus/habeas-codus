# Blueprint 01: Production Contract Redlining Agent Recipe

This blueprint synthesizes the production engineering patterns published by **Uber Engineering** (Word Add-in + LangGraph + time-decay precedent memory + deterministic overrides), **Harvey** (orchestrator-worker + minimal-edit reconciliation), and **Ironclad** (retrieve-then-verify) into a clean, adaptable architecture for builder-attorneys.

---

## 1. End-to-End Architecture

```mermaid
flowchart TD
    A["Counterparty .docx / .pdf"] --> B["1. Zero-Trust PII Vault & Layout Parser"]
    B --> C["2. Clause Boundary Segmenter + Defined-Term Graph"]
    C --> D["3. Playbook & Precedent Retriever (with Time-Decay)"]
    D --> E["4. Deterministic Knockout Rules Engine"]
    E -->|"Hard Rule Triggered"| G["6. Minimal-Edit OOXML Redline Compiler"]
    E -->|"Needs Judgment"| F["5. Structured LLM Clause Reviewer (Pydantic Schema)"]
    F --> G
    G --> H["Native Word Track Changes (w:ins / w:del + Rationale Comments)"]
    H --> I["Attorney Review in Microsoft Word (Lawyer Keeps the Pen)"]
```

---

## 2. Five Non-Negotiable Design Principles

1. **Meet Counsel Inside Microsoft Word:** Attorneys reject web portals that destroy formatting. Project `.docx` files into an anchor-addressed Markdown/Virtual DOM (e.g., [`dealfluence/adeu`](https://github.com/dealfluence/adeu) or [`JSv4/Docxodus`](https://github.com/JSv4/Docxodus)) and write back **native `w:ins`, `w:del`, and margin comments**.
2. **Deterministic Rules Sit *Above* the LLM:** Never ask an LLM to guess non-negotiable red lines (e.g., prohibited governing law, uncapped consequential damages, mandatory data-breach carve-outs). Evaluate hard boundaries deterministically first.
3. **Historical Decision Memory with Time Decay:** Static playbooks lag behind real negotiations. Store past attorney redlines and rationales in a vector/hybrid store (OpenSearch or `pgvector`) and apply an exponential decay weight (e.g., ~365-day half-life) so current market positions outrank stale edits.
4. **Minimal Effective Edit Bias:** Instruct and validate proposed redlines for *minimal diff distance* against the counterparty's drafting rather than full-paragraph rewrites.
5. **Mandatory Rationale Comments:** Every automated markup must emit a concise margin comment citing the triggered playbook rule or precedent ID.

---

## 3. Minimal Python Reference Pattern (Pydantic + Deterministic Guardrail + Native Redline Hook)

Below is a self-contained pattern showing how to pair **deterministic knockout rules**, **strict Pydantic structured outputs**, and **OOXML-ready edit proposals**:

```python
from __future__ import annotations

from datetime import datetime, timezone
import math
from typing import Literal
from pydantic import BaseModel, Field


class PlaybookRule(BaseModel):
    rule_id: str
    clause_topic: str
    standard_position: str
    fallback_position: str
    prohibited_patterns: list[str] = Field(default_factory=list)
    required_carveouts: list[str] = Field(default_factory=list)
    escalation_tier: Literal["GREEN", "YELLOW", "RED"] = "YELLOW"


class RedlineProposal(BaseModel):
    clause_id: str
    rule_id: str
    decision: Literal["ACCEPT", "MODIFY", "ESCALATE"]
    risk_tier: Literal["GREEN", "YELLOW", "RED"]
    source_quote: str = Field(description="Verbatim text span from the counterparty draft")
    proposed_replacement: str = Field(description="Minimal surgical edit preserving defined terms")
    attorney_comment: str = Field(description="Concise margin rationale citing rule_id")
    override_source: Literal["DETERMINISTIC_GUARDRAIL", "LLM_PLAYBOOK_REVIEW"]


def time_decay_weight(recorded_at: datetime, half_life_days: float = 365.0) -> float:
    """Uber-style exponential decay so recent attorney edits outrank stale precedents."""
    age_days = max(0.0, (datetime.now(timezone.utc) - recorded_at).total_seconds() / 86400.0)
    return math.pow(0.5, age_days / half_life_days)


def deterministic_knockout_check(
    clause_id: str,
    clause_text: str,
    rule: PlaybookRule,
) -> RedlineProposal | None:
    """Hard-coded guardrail layer evaluated before any generative model call."""
    lowered = clause_text.lower()
    for bad_phrase in rule.prohibited_patterns:
        if bad_phrase.lower() in lowered:
            return RedlineProposal(
                clause_id=clause_id,
                rule_id=rule.rule_id,
                decision="ESCALATE" if rule.escalation_tier == "RED" else "MODIFY",
                risk_tier=rule.escalation_tier,
                source_quote=clause_text,
                proposed_replacement=rule.fallback_position,
                attorney_comment=(
                    f"[{rule.rule_id}] Deterministic guardrail triggered: prohibited phrase "
                    f"'{bad_phrase}' detected. Restored fallback position."
                ),
                override_source="DETERMINISTIC_GUARDRAIL",
            )
    return None
```

### Wiring to Native `.docx` Track Changes
1. Extract numbered paragraphs with `adeu` (`read_docx`) or `python-docx`.
2. Run `deterministic_knockout_check` across each clause against `PlaybookRule` definitions.
3. For clauses passing deterministic checks, invoke your structured LLM reviewer (using local Ollama for air-gapped client matters or an enterprise zero-retention endpoint) constrained to `RedlineProposal`.
4. Compile `source_quote` -> `proposed_replacement` into native `w:ins` / `w:del` XML revisions + `attorney_comment` via `adeu` (`apply_edits_to_markdown` / `DocumentEngine`) and verify XML integrity before returning the `.docx` to counsel.
