"""Deterministic demo applicability and evidence/status rules."""
from datetime import date
from uuid import uuid4
from src.repository import database as repo
from src.schemas.models import Aircraft, Bulletin, ComplianceReport, ComplianceStatus


def scan_aircraft(aircraft_id: str, today: date | None = None) -> ComplianceReport:
    today = today or date.today()
    aircraft_row = repo.get_aircraft(aircraft_id)
    if not aircraft_row:
        raise ValueError(f"Unknown aircraft: {aircraft_id}")
    aircraft = Aircraft.model_validate(aircraft_row)
    engines = repo.get_engines(aircraft_id)
    parts = repo.get_parts(aircraft_id)
    bulletins = [Bulletin.model_validate(b) for b in repo.get_bulletins()]
    records = repo.get_maintenance_history(aircraft_id)
    engine_models = {e["engine_model"] for e in engines}
    part_numbers = {p["part_number"] for p in parts}

    def matches(bulletin: Bulletin) -> bool:
        engine_match = not bulletin.affected_engine_models or bool(engine_models.intersection(bulletin.affected_engine_models))
        part_match = not bulletin.affected_parts or bool(part_numbers.intersection(bulletin.affected_parts))
        return engine_match and part_match

    candidate_bulletins = [b for b in bulletins if matches(b)]
    applicable, serial_unknown = [], set()
    for bulletin in candidate_bulletins:
        if not bulletin.affected_serial_numbers:
            applicable.append(bulletin)
            continue
        candidate_parts = [p for p in parts if p["part_number"] in bulletin.affected_parts]
        known_serials = {p.get("serial_number") for p in candidate_parts if p.get("serial_number")}
        if known_serials.intersection(bulletin.affected_serial_numbers):
            applicable.append(bulletin)
        elif candidate_parts and any(not p.get("serial_number") for p in candidate_parts):
            # Keep a possible match visible; missing serials cannot be treated as a negative match.
            applicable.append(bulletin)
            serial_unknown.add(bulletin.bulletin_id)
    completed, open_items, overdue, unknown, citations, escalation = [], [], [], [], [], []
    for bulletin in applicable:
        citation = f"{bulletin.bulletin_id} · {bulletin.regulation_citation} · {bulletin.source_file} · §{bulletin.source_section}"
        citations.append(citation)
        matching = [m for m in records if m["bulletin_id"] == bulletin.bulletin_id]
        applicable_parts = [p for p in parts if p["part_number"] in bulletin.affected_parts] if bulletin.affected_parts else []
        serial_missing = bulletin.bulletin_id in serial_unknown or (bool(applicable_parts) and any(not p.get("serial_number") for p in applicable_parts))
        verified = any(m["action_status"] == "COMPLETED" and m.get("evidence_id") and
                       (not m.get("part_serial") or not applicable_parts or
                        m.get("part_serial") in {p.get("serial_number") for p in applicable_parts})
                       for m in matching)
        incomplete_completion = any(m["action_status"] == "COMPLETED" for m in matching) and not verified
        if verified and not serial_missing:
            completed.append(bulletin.bulletin_id)
            continue
        if serial_missing or incomplete_completion:
            unknown.append(bulletin.bulletin_id)
            if bulletin.safety_critical:
                escalation.append(f"{bulletin.bulletin_id}: safety-critical evidence or serial data is incomplete")
            continue
        if bulletin.due_cycles_since_new is not None:
            if not applicable_parts or any(p.get("cycles_since_new") is None or p.get("piece_part_exposure_after_effective") is None for p in applicable_parts):
                unknown.append(bulletin.bulletin_id)
                if bulletin.safety_critical:
                    escalation.append(f"{bulletin.bulletin_id}: cycle or piece-part exposure data is missing")
                continue
            exposure_due = any(bool(p.get("piece_part_exposure_after_effective")) for p in applicable_parts)
            cycle_limit_exceeded = any(p["cycles_since_new"] > bulletin.due_cycles_since_new for p in applicable_parts)
            if exposure_due or cycle_limit_exceeded:
                overdue.append(bulletin.bulletin_id)
                escalation.append(f"{bulletin.bulletin_id}: sample record meets the configured action trigger")
            else:
                open_items.append(bulletin.bulletin_id)
            continue
        if bulletin.due_date and bulletin.due_date < today:
            overdue.append(bulletin.bulletin_id)
            if bulletin.safety_critical or bulletin.mandatory:
                escalation.append(f"{bulletin.bulletin_id}: configured due date passed without verified completion")
        else:
            open_items.append(bulletin.bulletin_id)

    if unknown:
        status = ComplianceStatus.UNKNOWN
    elif overdue:
        status = ComplianceStatus.OVERDUE
    elif open_items:
        status = ComplianceStatus.OPEN
    else:
        status = ComplianceStatus.COMPLIANT
    if not citations:
        summary = "No loaded public directive matched the training aircraft configuration. This result is limited to the one-document demonstration set."
        details = []
        reference = bulletins[0] if bulletins else None
        if reference:
            if not engine_models.intersection(reference.affected_engine_models):
                details.append(f"Engine model {', '.join(sorted(engine_models)) or 'missing'} is not listed in this AD.")
            elif not part_numbers.intersection(reference.affected_parts):
                details.append(f"Installed part number {', '.join(sorted(part_numbers)) or 'missing'} does not match this AD.")
            else:
                part_serials = {p.get("serial_number") for p in parts if p.get("serial_number")}
                details.append(f"Part serial {', '.join(sorted(part_serials)) or 'missing'} is not on this AD's affected serial-number list.")
    else:
        summary = (f"{len(applicable)} possible match(es): {len(completed)} verified complete, "
                   f"{len(open_items)} open, {len(overdue)} overdue, {len(unknown)} unknown. "
                   "Review the FAA source and training-record assumptions.")
        details = []
        if overdue:
            details.append("The training record meets the AD action trigger and has no verified completion record.")
        elif unknown:
            details.append("The training record is missing a serial number, cycle count, or completion evidence needed for a clear result.")
        elif open_items:
            open_bulletins = [b for b in applicable if b.bulletin_id in open_items]
            if any(b.document_type == "SB" for b in open_bulletins):
                details.append("The training record matches an illustrative document; its sample review date has not arrived.")
            else:
                details.append("The listed part matches, but the training cycle count is still below the AD trigger and no completion is recorded.")
        elif completed:
            details.append("The training record contains completion evidence for the matching AD item.")
    return ComplianceReport(
        scan_id=f"SCAN-{uuid4().hex[:10].upper()}", aircraft_id=aircraft.aircraft_id,
        scanned_at=__import__("datetime").datetime.now().astimezone(), compliance_status=status,
        applicable_bulletins=[b.bulletin_id for b in applicable], completed_items=completed,
        open_items=open_items, overdue_items=overdue, unknown_items=unknown,
        escalation_flags=escalation, citations=citations, summary=summary, finding_details=details)
