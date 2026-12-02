"""Capability probe registry for habeas-codus assessor."""

from __future__ import annotations

from assessor.probes.citations import run_probe as run_citations_probe
from assessor.probes.docx_redline import run_probe as run_docx_redline_probe
from assessor.probes.mcp_protocol import run_probe as run_mcp_protocol_probe
from assessor.probes.skill_pack import run_probe as run_skill_pack_probe
from assessor.probes.text_redline import run_probe as run_text_redline_probe

PROBE_REGISTRY = {
    "docx_redline": run_docx_redline_probe,
    "citations": run_citations_probe,
    "text_redline": run_text_redline_probe,
    "mcp_protocol": run_mcp_protocol_probe,
    "skill_pack": run_skill_pack_probe,
}
