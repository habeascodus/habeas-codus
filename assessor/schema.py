"""Data schemas and weighted scoring model for capability assessments."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


# Dimensions a probe does not actually measure are left as None and excluded;
# the remaining weights are renormalized, so a score never includes made-up numbers.
WEIGHTS: dict[str, float] = {
    "reproducibility": 0.20,
    "interface_surface": 0.15,
    "functional_accuracy": 0.40,
    "confidentiality_posture": 0.15,
    "attorney_ergonomics": 0.10,
}


@dataclass
class TargetManifest:
    slug: str
    name: str
    repo_url: str
    category: str
    probe_type: str
    runtime: str
    license: str
    offline_expected: bool
    summary: str
    install_mode: str = "uv"  # uv | repo_only | node
    python_package: str | None = None
    mcp_command: list[str] = field(default_factory=list)
    subdir: str | None = None
    notes: str = ""


@dataclass
class AssertionResult:
    name: str
    passed: bool
    detail: str
    metric_value: Any = None


@dataclass
class DimensionScores:
    reproducibility: float | None = None
    interface_surface: float | None = None
    functional_accuracy: float | None = None
    confidentiality_posture: float | None = None
    attorney_ergonomics: float | None = None

    def weighted_total(self) -> float | None:
        """Weighted mean over measured dimensions only; None if nothing was measured."""
        num = den = 0.0
        for name, weight in WEIGHTS.items():
            value = getattr(self, name)
            if value is not None:
                num += value * weight
                den += weight
        return round(num / den, 1) if den else None


@dataclass
class CapabilityReport:
    slug: str
    name: str
    repo_url: str
    category: str
    probe_type: str
    assessed_at_utc: str
    commit_sha: str
    execution_mode: str
    license: str
    cold_start_seconds: float
    probe_duration_seconds: float
    status: str  # PASS | PARTIAL | FAIL | STATIC (structure checked, behavior not run)
    scores: DimensionScores
    overall_score: float | None
    assertions: list[AssertionResult]
    discovered_surface: dict[str, Any]
    offline_verified: bool
    summary_findings: list[str]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data
