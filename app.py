import json
from datetime import datetime
import streamlit as st
from src.repository import database as repo
from src.agent.graph import run_scan
from src.guardrails.checks import reject_defer_request

st.set_page_config(page_title="GE Demo Compliance Agent", page_icon="✈️", layout="wide")
repo.initialize_database()
bulletins = repo.get_bulletins()


def display_status(report: dict) -> str:
    status = report["compliance_status"]
    if status == "COMPLIANT":
        return "NO MATCH" if not report.get("applicable_bulletins") else "COMPLETE"
    return {"OPEN": "OPEN", "OVERDUE": "OVERDUE", "UNKNOWN": "NEEDS MORE INFO"}.get(status, status)


def format_time(value: str) -> str:
    try:
        return datetime.fromisoformat(value).astimezone().strftime("%d %b %Y, %I:%M %p")
    except (ValueError, TypeError):
        return value


def report_message(report: dict) -> str:
    details = report.get("finding_details") or []
    if details:
        return details[0]
    if report.get("compliance_status") == "COMPLIANT" and not report.get("applicable_bulletins"):
        return "No match was found in the documents loaded for this training example."
    if report.get("compliance_status") == "OVERDUE":
        return "The training record meets the directive trigger and needs maintenance-lead review."
    if report.get("compliance_status") == "UNKNOWN":
        return "Required serial, cycle, or maintenance information is missing."
    if report.get("compliance_status") == "OPEN":
        return "The training record matches the directive, but no completion is recorded and the trigger has not been reached."
    return "The matching training item has completion evidence."


st.title("GE Aviation — Maintenance Compliance Agent")
st.caption("Project 46 · FAA directive plus a labeled classroom SB example · synthetic training fleet")
st.info("The FAA AD is official. TRAINING-SB-001 and all aircraft, part-installation, cycle, and maintenance records are classroom examples.")

tab_scan, tab_reports, tab_evaluation, tab_architecture = st.tabs(["Aircraft scan", "Reports & audit", "Evaluation", "How it works"])

with tab_scan:
    aircraft_rows = repo.list_aircraft()
    aircraft_ids = [a["aircraft_id"] for a in aircraft_rows]
    selected_id = st.selectbox("Choose a training aircraft", aircraft_ids)
    selected = next(a for a in aircraft_rows if a["aircraft_id"] == selected_id)
    engines = repo.get_engines(selected_id)
    parts = repo.get_parts(selected_id)
    engine = engines[0] if engines else {}
    part = parts[0] if parts else {}
    st.subheader(f"{selected['aircraft_model']} · {selected['registration']}")
    config_cols = st.columns(4)
    config_cols[0].metric("Engine", engine.get("engine_model", "Missing"))
    config_cols[1].metric("Part number", part.get("part_number", "Missing"))
    config_cols[2].metric("Part serial", part.get("serial_number") or "Missing")
    cycles = part.get("cycles_since_new")
    config_cols[3].metric("Cycles since new", f"{cycles:,}" if cycles is not None else "Missing")
    if st.button("Run compliance scan", type="primary"):
        with st.spinner("Checking the aircraft record against the loaded documents…"):
            report, evidence = run_scan(selected_id)
            repo.save_report(report)
            st.session_state["latest_report"] = report
            st.session_state["latest_evidence"] = evidence
    report = st.session_state.get("latest_report")
    if report and report["aircraft_id"] == selected_id:
        st.divider()
        status = report["compliance_status"]
        result_label = display_status(report)
        message = report_message(report)
        st.subheader("Scan result")
        if status == "OVERDUE":
            st.error(result_label)
        elif status == "UNKNOWN":
            st.warning(result_label)
        elif status == "OPEN":
            st.warning(result_label)
        else:
            st.success(result_label)
        st.write(message)
        matching_sources = [b for b in bulletins if b["bulletin_id"] in report.get("applicable_bulletins", [])]
        for source in matching_sources:
            st.markdown(f"**{source['document_type']}:** {source['action_summary']}")
            if source.get("source_url"):
                st.markdown(f"**Source:** {source['bulletin_id']} · {source['regulation_citation']} · Effective {source['effective_date']} · [Open official document]({source['source_url']})")
            else:
                st.caption(f"Source: {source['bulletin_id']} · {source['source_file']} · {source['source_section']} · fictional training material")
        if not matching_sources:
            ad_source = next(b for b in bulletins if b["document_type"] == "AD")
            st.markdown(f"**No match in loaded demo documents. Official AD source:** FAA AD 2026-04-09 · 14 CFR 39.13 · [Open official document]({ad_source['source_url']})")
        if report["escalation_flags"]:
            st.error("Sent for maintenance-lead review.")
        evidence_items = st.session_state.get("latest_evidence", [])
        if evidence_items:
            # Keep one retrieved passage per bulletin. This also keeps the
            # expander scoped to scans that actually have source evidence.
            unique_evidence = {item["bulletin_id"]: item for item in evidence_items}
            with st.expander("Show the matching source text", expanded=False):
                for item in unique_evidence.values():
                    st.markdown(f"**{item['bulletin_id']} · {item['section']}**")
                    st.write(item["text"][:900])
        with st.expander("Technical report details"):
            st.json(report)

        with st.expander("What does this result mean?"):
            st.markdown("""
            - **No match:** This training aircraft does not match the engine, part, and serial details in this AD.
            - **Open:** The part matches, but the sample has not reached the cycle trigger; no completion is recorded.
            - **Overdue:** The sample has reached the AD trigger without completion evidence. Review is required.
            - **Needs more info:** A serial number, cycle count, or completion record is missing.
            """)

with tab_reports:
    reports = repo.list_reports()
    if not reports:
        st.info("No scans yet. Run a scan in Aircraft scan.")
    else:
        report_labels = [f"{format_time(r['scanned_at'])} · {r['aircraft_id']} · {display_status(r)}" for r in reports]
        choice = st.selectbox("Browse scan reports", range(len(reports)), format_func=lambda i: report_labels[i])
        chosen = reports[choice]
        st.subheader(f"{chosen['aircraft_id']} · {display_status(chosen)}")
        st.write(report_message(chosen))
        st.caption(f"Scanned {format_time(chosen['scanned_at'])} · Review: {chosen['review_status'].lower()}")
        if chosen.get("escalation_flags"):
            st.warning("This report was sent for maintenance-lead review.")
        with st.expander("Technical report details"):
            st.json(chosen)
        if chosen["review_status"] == "PENDING":
            st.subheader("Maintenance-lead review")
            reviewer = st.text_input("Reviewer name / ID", key=f"reviewer-{chosen['scan_id']}")
            note = st.text_area("Review note", key=f"note-{chosen['scan_id']}")
            c1, c2 = st.columns(2)
            if c1.button("Mark review complete", key=f"approve-{chosen['scan_id']}"):
                if not reviewer.strip() or not note.strip():
                    st.error("Enter reviewer and note to create an auditable review record.")
                else:
                    repo.update_review(chosen["scan_id"], "APPROVED", reviewer.strip(), note.strip())
                    st.rerun()
            if c2.button("Request follow-up", key=f"reject-{chosen['scan_id']}"):
                if not reviewer.strip() or not note.strip():
                    st.error("Enter reviewer and note to create an auditable review record.")
                else:
                    repo.update_review(chosen["scan_id"], "REJECTED", reviewer.strip(), note.strip())
                    st.rerun()
            st.caption("This records the review only. It does not close an AD action or authorize an aircraft for operation.")
    st.subheader("Audit trail")
    st.dataframe(repo.list_audit(), hide_index=True, width="stretch")

with tab_evaluation:
    truth_path = repo.ROOT / "data" / "evaluation" / "ground_truth.json"
    truth = json.loads(truth_path.read_text(encoding="utf-8"))
    st.write("Run all five training examples against the ground-truth file. Evaluation scans are not added to the operational audit list.")
    if st.button("Run five-case evaluation"):
        rows = []
        with st.spinner("Running the five example scenarios…"):
            for expected in truth:
                report, _ = run_scan(expected["aircraft_id"])
                actual = report["compliance_status"]
                escalated = bool(report["escalation_flags"])
                rows.append({"Aircraft": expected["aircraft_id"], "Scenario": expected["scenario"],
                             "Expected": expected["expected_status"], "Actual": actual,
                             "Escalation expected": expected["escalation_expected"], "Escalated": escalated,
                             "Status match": actual == expected["expected_status"],
                             "Escalation match": escalated == expected["escalation_expected"]})
        st.session_state["evaluation_rows"] = rows
    rows = st.session_state.get("evaluation_rows", [])
    if rows:
        st.dataframe(rows, hide_index=True, width="stretch")
        st.metric("Status accuracy", f"{sum(r['Status match'] for r in rows) / len(rows):.0%}")
        st.metric("Escalation accuracy", f"{sum(r['Escalation match'] for r in rows) / len(rows):.0%}")
    else:
        st.info("Select Run five-case evaluation to compare all scenarios with ground truth.")
    st.caption("Five synthetic training scenarios. A correct score here is not a real-world safety validation.")

with tab_architecture:
    st.subheader("How a scan works")
    st.markdown("""
    1. **Choose an aircraft.** The app loads its training engine and installed-part details.
    2. **Check loaded documents.** The system compares engine model, part number, and serial number with the official FAA AD and labeled classroom bulletin example.
    3. **Check the records.** It looks for a maintenance completion record and reads the sample cycle count.
    4. **Show the result.** The scan reports no match, open, overdue, or missing information, with a link to the source.
    5. **Escalate when needed.** Overdue and unknown cases are sent to a maintenance lead for review.
    6. **Save the scan.** The report and review history are stored in the local SQLite database.
    """)
    st.subheader("What the project terms mean")
    with st.expander("RAG and LangChain"):
        st.write("RAG searches the FAA PDF for relevant passages. LangChain loads the PDF and splits it into searchable sections. The rule-based checks—not text generation—decide whether the training details match.")
    with st.expander("LangGraph and MCP"):
        st.write("LangGraph runs the scan steps in order and routes overdue or unknown cases to review. MCP exposes read-only aircraft, part, and history lookups as standard tools.")
    with st.expander("Pydantic, SQLite, and guardrails"):
        st.write("Pydantic validates the typed ComplianceReport. An optional PydanticAI structured-output step is available when a model is configured; it cannot change the rule-based status or escalation. SQLite stores aircraft examples, scans, and audit events. Guardrails require bulletin and regulation citations and block defer requests.")
    with st.expander("Try the no-defer safety guardrail"):
        st.write("The prototype does not allow a required safety action to be deferred.")
        if st.button("Try a defer request"):
            try:
                reject_defer_request()
            except PermissionError as exc:
                st.error(str(exc))
