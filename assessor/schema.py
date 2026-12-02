"""Data schemas and weighted scoring model for capability assessments."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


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
    reproducibility: float
    interface_surface: float
    functional_accuracy: float
    confidentiality_posture: float
    attorney_ergonomics: float

    def weighted_total(self) -> float:
        total = (
            self.reproducibility * WEIGHTS["reproducibility"]
            + self.interface_surface * WEIGHTS["interface_surface"]
            + self.functional_accuracy * WEIGHTS["functional_accuracy"]
            + self.confidentiality_posture * WEIGHTS["confidentiality_posture"]
            + self.attorney_ergonomics * WEIGHTS["attorney_ergonomics"]
        )
        return round(total, 1)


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
    status: str  # PASS | PARTIAL | FAIL
    scores: DimensionScores
    overall_score: float
    assertions: list[AssertionResult]
    discovered_surface: dict[str, Any]
    offline_verified: bool
    summary_findings: list[str]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data
