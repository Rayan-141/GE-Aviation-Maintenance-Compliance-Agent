"""LangChain tools for read-only aircraft and compliance lookups."""
from langchain_core.tools import tool
from src.repository import database as repo


@tool
def aircraft_history_lookup(aircraft_id: str) -> dict:
    """Return synthetic aircraft, engine, part, and maintenance history records."""
    return {"aircraft": repo.get_aircraft(aircraft_id), "engines": repo.get_engines(aircraft_id),
            "parts": repo.get_parts(aircraft_id), "maintenance": repo.get_maintenance_history(aircraft_id)}


@tool
def bulletin_applicability_lookup(engine_models: list[str], part_numbers: list[str], part_serials: list[str]) -> list[str]:
    """Return possible FAA AD matches; any configured engine, part, and serial limits must match."""
    matches = []
    for bulletin in repo.get_bulletins():
        engine_match = not bulletin["affected_engine_models"] or bool(set(engine_models).intersection(bulletin["affected_engine_models"]))
        part_match = not bulletin["affected_parts"] or bool(set(part_numbers).intersection(bulletin["affected_parts"]))
        serial_match = not bulletin["affected_serial_numbers"] or not part_serials or bool(set(part_serials).intersection(bulletin["affected_serial_numbers"]))
        if engine_match and part_match and serial_match:
            matches.append(bulletin["bulletin_id"])
    return matches


@tool
def part_compliance_status_lookup(aircraft_id: str, part_number: str) -> dict:
    """Return installed part serials and matching synthetic maintenance evidence."""
    parts = [p for p in repo.get_parts(aircraft_id) if p["part_number"] == part_number]
    serials = {p.get("serial_number") for p in parts}
    records = [m for m in repo.get_maintenance_history(aircraft_id)
               if not m.get("part_serial") or m.get("part_serial") in serials]
    return {"aircraft_id": aircraft_id, "part_number": part_number, "installed_parts": parts,
            "related_maintenance_records": records,
            "data_complete": bool(parts) and all(p.get("serial_number") for p in parts)}
