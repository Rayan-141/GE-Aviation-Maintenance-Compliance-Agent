# Case-study checklist and honest project status

This is the map from the assignment to the working project. “Implemented” means present in the code and demonstrated with the five training examples. It does not mean approved for real aircraft operations.

| Case-study item | Status | Where to show it |
|---|---|---|
| Custom MCP server: bulletins, directives, history, part/serial lookup | Implemented as read-only tools. Includes one official FAA AD and one clearly fictional service-bulletin format example; no real GE service bulletin is included | `src/mcp_server/server.py`; run `python -m src.mcp_server.server` |
| LangChain document loader and retrieval | Implemented for the official FAA AD PDF and labeled training SB text, with source-filtered retrieval and a local keyword fallback | `src/rag/retriever.py`; scan, then expand matching source text |
| LangChain history, applicability and part-status tools | Implemented and called by the LangGraph scan | `src/agent/tools.py`, `src/agent/graph.py` |
| LangGraph workflow and mandatory escalation route | Implemented; unknown and overdue scenarios enter the escalation node before report and human review | `src/agent/graph.py`; use AIR-002 or AIR-005 |
| Citations for bulletin and regulation | Implemented; guardrail requires the regulation citation for each possible AD match | `src/compliance/engine.py`, `src/guardrails/checks.py`; view technical report details |
| No-defer safety guardrail | Implemented; defer attempt raises a permission error | How it works → Try the no-defer safety guardrail |
| Audit log for scans and human review | Implemented in SQLite | Reports & audit tab |
| Typed Aircraft, Bulletin and ComplianceReport | Implemented with Pydantic models | `src/schemas/models.py` |
| PydanticAI typed report | Optional provider-backed structured-output step is implemented. It is off by default, and its safety-critical fields are checked against the deterministic report; without a configured model, local Pydantic validation is used | `src/agent/typed_report.py`; explain the optional setup in `docs/VIVA.md` |
| Streamlit aircraft selector and report browser | Implemented | Aircraft scan and Reports & audit tabs |
| Five-aircraft evaluation set with expected status | Implemented; the button runs all five current graph scenarios against `data/evaluation/ground_truth.json` | Evaluation tab → Run five-case evaluation |
| README and bulletin format documentation | Implemented | `README.md`, `data/bulletins/FAA-AD-2026-04-09.md` |
| Presentation and viva material | 13-slide editable PowerPoint with speaker notes, plus speaking outline, walkthrough, and viva Q&A | `outputs/GE_Aviation_Maintenance_Compliance_Agent.pptx`, `docs/PROJECT_WALKTHROUGH.md`, `docs/VIVA.md` |

## Demo run-through

1. Open **Aircraft scan** and choose AIR-001. Explain that the sample serial does not match the AD's affected serial list.
2. Choose AIR-002. Show the 7,701-cycle training record, OVERDUE status, citation, and maintenance-lead escalation.
3. Choose AIR-003. Show OPEN: the training record is below the configured 7,700-cycle trigger and has no completion record.
4. Choose AIR-005. Show NEEDS MORE INFO and explain why missing serial/cycle evidence triggers escalation.
5. Open **Reports & audit** to show saved scans, reviewer fields, and audit events.
6. Open **Evaluation** and click **Run five-case evaluation** to compare current results with the five expected cases.
7. Open **How it works** and demonstrate that a defer request is blocked.

## Data and scope

The FAA AD text is an official public document. `TRAINING-SB-001` is an explicitly fictional classroom format example because an approved GE service bulletin is not included. Aircraft IDs, registrations, installed parts, serials, cycle counts, and maintenance history are synthetic classroom records. The UI requires human review and does not authorize maintenance, dispatch, deferral, or flight.
