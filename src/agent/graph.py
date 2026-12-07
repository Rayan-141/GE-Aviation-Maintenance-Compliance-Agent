"""Explicit LangGraph state machine with a mandatory escalation branch."""
from typing import TypedDict, Any
from src.compliance.engine import scan_aircraft
from src.guardrails.checks import validate_report
from src.rag.retriever import retrieve_evidence
from src.agent.tools import aircraft_history_lookup, bulletin_applicability_lookup, part_compliance_status_lookup
from src.agent.typed_report import typed_report
from src.repository import database as repo

try:
    from langgraph.graph import StateGraph, END
except ImportError as exc:
    raise RuntimeError("Install the project dependencies with `python -m pip install -r requirements.txt` to run LangGraph.") from exc


class ScanState(TypedDict, total=False):
    aircraft_id: str
    aircraft: dict[str, Any]
    engines: list[dict[str, Any]]
    applicable_ids: list[str]
    report: dict[str, Any]
    evidence: list[dict[str, Any]]
    route: str
    history_count: int
    history: dict[str, Any]
    parts: list[dict[str, Any]]


def load_aircraft(state: ScanState) -> dict:
    history = aircraft_history_lookup.invoke({"aircraft_id": state["aircraft_id"]})
    aircraft = history["aircraft"]
    if not aircraft:
        raise ValueError(f"Unknown aircraft {state['aircraft_id']}")
    return {"aircraft": aircraft, "history": history}


def load_engine_config(state: ScanState) -> dict:
    history = state["history"]
    return {"engines": history["engines"], "parts": history["parts"]}


def check_applicable_bulletins(state: ScanState) -> dict:
    report = scan_aircraft(state["aircraft_id"])
    tool_matches = bulletin_applicability_lookup.invoke({
        "engine_models": [e["engine_model"] for e in state.get("engines", [])],
        "part_numbers": [p["part_number"] for p in state.get("parts", [])],
        "part_serials": [p["serial_number"] for p in state.get("parts", []) if p.get("serial_number")]})
    if set(tool_matches) != set(report.applicable_bulletins):
        raise ValueError("Applicability lookup and compliance rule results disagree; review required.")
    return {"applicable_ids": report.applicable_bulletins, "report": report.model_dump(mode="json")}


def check_prior_compliance(state: ScanState) -> dict:
    history = state.get("history", {})
    matched_bulletins = [b for b in repo.get_bulletins()
                         if b["bulletin_id"] in state.get("applicable_ids", [])]
    part_checks = [part_compliance_status_lookup.invoke({"aircraft_id": state["aircraft_id"], "part_number": part_number})
                   for b in matched_bulletins for part_number in b["affected_parts"]]
    return {"history_count": len(history.get("maintenance", [])), "part_status": part_checks}


def identify_overdue(state: ScanState) -> dict:
    report = state["report"]
    flags = report["escalation_flags"]
    route = "escalation" if flags or report["unknown_items"] or report["overdue_items"] else "review"
    return {"route": route}


def draft_compliance_report(state: ScanState) -> dict:
    report = scan_aircraft(state["aircraft_id"])
    if state.get("route") == "escalation" and not report.escalation_flags:
        report.escalation_flags.append("Mandatory maintenance-lead review: unresolved item")
    report = validate_report(report)
    report = typed_report(report)
    query = "maintenance action inspection requirement applicability evidence " + " ".join(report.applicable_bulletins)
    evidence = retrieve_evidence(query, report.applicable_bulletins)
    report_dict = report.model_dump(mode="json")
    return {"report": report_dict, "evidence": evidence}


def mandatory_escalation(state: ScanState) -> dict:
    # Graph route itself records that a human must review this report.
    report = dict(state["report"])
    if not report["escalation_flags"]:
        report["escalation_flags"] = ["Mandatory maintenance-lead review: unresolved/overdue item"]
    return {"report": report}


def maintenance_lead_review(state: ScanState) -> dict:
    # Human review is completed in the Streamlit report browser, never by the model.
    return state


def route_after_identification(state: ScanState) -> str:
    return "mandatory_escalation" if state.get("route") == "escalation" else "draft_compliance_report"


def build_graph():
    graph = StateGraph(ScanState)
    graph.add_node("load_aircraft", load_aircraft)
    graph.add_node("load_engine_config", load_engine_config)
    graph.add_node("check_applicable_bulletins", check_applicable_bulletins)
    graph.add_node("check_prior_compliance", check_prior_compliance)
    graph.add_node("identify_overdue", identify_overdue)
    graph.add_node("draft_compliance_report", draft_compliance_report)
    graph.add_node("mandatory_escalation", mandatory_escalation)
    graph.add_node("maintenance_lead_review", maintenance_lead_review)
    graph.set_entry_point("load_aircraft")
    graph.add_edge("load_aircraft", "load_engine_config")
    graph.add_edge("load_engine_config", "check_applicable_bulletins")
    graph.add_edge("check_applicable_bulletins", "check_prior_compliance")
    graph.add_edge("check_prior_compliance", "identify_overdue")
    graph.add_conditional_edges("identify_overdue", route_after_identification,
                                {"mandatory_escalation": "mandatory_escalation", "draft_compliance_report": "draft_compliance_report"})
    graph.add_edge("mandatory_escalation", "draft_compliance_report")
    graph.add_edge("draft_compliance_report", "maintenance_lead_review")
    graph.add_edge("maintenance_lead_review", END)
    return graph.compile()


def run_scan(aircraft_id: str) -> tuple[dict, list[dict]]:
    result = build_graph().invoke({"aircraft_id": aircraft_id})
    return result["report"], result.get("evidence", [])
