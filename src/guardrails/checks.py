"""Fail-closed checks before a report can be shown or persisted."""
from src.schemas.models import ComplianceReport
from src.repository import database as repo


def validate_report(report: ComplianceReport) -> ComplianceReport:
    bulletins = {b["bulletin_id"]: b for b in repo.get_bulletins()}
    for bulletin_id in report.applicable_bulletins:
        citation = next((item for item in report.citations if bulletin_id in item), None)
        if not citation:
            raise ValueError(f"Every possible match must cite its source document: {bulletin_id}")
        bulletin = bulletins.get(bulletin_id)
        if bulletin and bulletin["document_type"] == "AD" and bulletin["regulation_citation"] not in citation:
            raise ValueError(f"Every possible AD match must cite {bulletin['regulation_citation']}.")
    if report.overdue_items and not report.escalation_flags:
        raise ValueError("Overdue items cannot bypass mandatory escalation.")
    if report.unknown_items and not report.escalation_flags:
        raise ValueError("Unknown items require review escalation in this prototype.")
    return report


def reject_defer_request(*_args, **_kwargs):
    raise PermissionError("This prototype has no defer/ignore action for required safety items.")
