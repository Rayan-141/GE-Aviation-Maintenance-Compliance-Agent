"""Optional PydanticAI structured-output pass; deterministic rules remain authoritative."""
import json
import logging
import os
from typing import Any

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")

from pydantic_ai import Agent

from src.schemas.models import ComplianceReport


SAFETY_FIELDS = (
    "scan_id", "aircraft_id", "scanned_at", "compliance_status",
    "applicable_bulletins", "completed_items", "open_items", "overdue_items",
    "unknown_items", "escalation_flags", "citations", "review_status",
    "review_note", "review_by",
)


def typed_report(report: ComplianceReport, model: Any | None = None) -> ComplianceReport:
    """Validate with Pydantic and optionally request the same typed object from PydanticAI.

    Set COMPLIANCE_REPORT_MODEL (for example ``openai:<model-name>``) to enable
    the provider-backed path. Without it, local Pydantic validation is used.
    Model failures or safety-field changes fall back to deterministic rules.
    """
    baseline = ComplianceReport.model_validate(report)
    configured_model = model or os.getenv("COMPLIANCE_REPORT_MODEL")
    if not configured_model:
        return baseline

    agent = Agent(
        configured_model,
        output_type=ComplianceReport,
        instructions=(
            "Return the supplied compliance report as the requested typed object. "
            "Do not recalculate, reinterpret, omit, or change any field. The input "
            "was produced by deterministic rules and is authoritative."
        ),
        retries=1,
    )
    try:
        result = agent.run_sync(json.dumps(baseline.model_dump(mode="json")))
        candidate = ComplianceReport.model_validate(result.output)
        expected = baseline.model_dump(mode="json")
        actual = candidate.model_dump(mode="json")
        if any(actual[field] != expected[field] for field in SAFETY_FIELDS):
            return baseline
        candidate.summary = baseline.summary
        candidate.finding_details = baseline.finding_details
        return candidate
    except Exception as exc:
        # A provider outage must not block the deterministic training scan.
        logging.warning("PydanticAI report pass failed; using deterministic report: %s", exc)
        return baseline
