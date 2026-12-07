# Project walkthrough and code guide

## 1. What the project does

The user selects one of five synthetic training aircraft. The application checks the record against public FAA AD 2026-04-09, using engine model, HPC stage 5 blisk part number, listed serial numbers, and the AD's 7,700-cycle threshold. It retrieves the cited source passage, validates a concise report, and stores the scan. A LangGraph conditional route requires escalation for a sample above the threshold or missing critical information.

The AD is real and linked to the official Federal Register. Aircraft registrations, installed-part records, serial-to-aircraft assignments, cycle counts, and maintenance histories are synthetic. The results show how the prototype handles those training records; they do not establish a real aircraft's status.

## 2. Architecture in plain words

```mermaid
flowchart TD
  S[Streamlit: choose aircraft] --> G[LangGraph: coordinate steps]
  G --> D[SQLite: configuration + maintenance records]
  G --> R[Deterministic rules: applicability + status]
  G --> L[LangChain loader and splitter]
  L --> C[Chroma: retrieve relevant passage]
  R --> V[Pydantic + guardrails]
  C --> V
  V --> H[Report + mandatory human review]
  H --> A[SQLite audit log]
  M[MCP server: standard read-only tools] --> D
```

## 3. Exact workflow

1. `load_aircraft`: fetch the selected aircraft row.
2. `load_engine_config`: fetch engine and installed part rows.
3. `check_applicable_bulletins`: compare configured engine models and part numbers. Every configured filter on a bulletin must match; a bulletin with only an engine filter needs that engine, while one with both engine and part filters needs both. This uses deterministic set matching.
4. `check_prior_compliance`: retrieve maintenance records.
5. `identify_overdue`: inspect evidence, recorded piece-part exposure, and cycles since new; choose the escalation route where needed.
6. `mandatory_escalation`: ensure unresolved high-risk findings cannot skip review.
7. `draft_compliance_report`: create the Pydantic output and retrieve document passages.
8. `maintenance_lead_review`: leave the report pending for the user interface's named human reviewer.
9. `save_report`: store the serialized report and scan audit event in SQLite.

In `src/agent/graph.py`, `ScanState` is a TypedDict: it describes the shared fields passed between nodes. A node is a Python function that accepts state and returns updates. `add_edge` fixes the next step; `add_conditional_edges` selects the escalation or ordinary drafting route. Both paths end at review.

## 4. Status logic

For the loaded FAA AD and synthetic training record:

- Verified completion requires `action_status == COMPLETED` and a non-empty `evidence_id`; part-specific matching also checks the serial when supplied.
- A completed record without verifiable evidence, or a missing serial for an applicable part, becomes `UNKNOWN`.
- If the engine, part number, and listed serial match, a cycle count above 7,700 or a recorded post-effective-date piece-part exposure without verified replacement becomes `OVERDUE` and escalates.
- A matching part below the cycle threshold and without a recorded exposure is `OPEN` in this demonstration.
- Missing serial or cycle evidence becomes `UNKNOWN`, never a non-match.
- An aircraft status is `UNKNOWN` if any item is unknown; otherwise `OVERDUE` if any is overdue; otherwise `OPEN` if any is open; otherwise `COMPLIANT` for the configured demo set.

These outcomes use one real AD, one fictional SB format example, and synthetic training records; they are not a real-world compliance determination. Missing or ambiguous information never counts as completed.

## 5. File-by-file code map

| File | Main code | Why it exists |
|---|---|---|
| `app.py` | `st.selectbox`, `run_scan`, tables, review controls | User-facing scan and report browser |
| `src/schemas/models.py` | `Aircraft`, `Bulletin`, `ComplianceReport` | Pydantic validates required fields and allowed values |
| `src/repository/database.py` | `initialize_database`, query functions, persistence | SQLite tables and simple data-access layer |
| `src/compliance/engine.py` | `scan_aircraft` | Deterministic matching, evidence checks and statuses |
| `src/rag/retriever.py` | `retrieve_evidence` | LangChain document loading/chunking, Chroma retrieval, cited fallback |
| `src/agent/graph.py` | state, nodes, edges, `run_scan` | LangGraph orchestration and mandatory route |
| `src/agent/typed_report.py` | Optional PydanticAI structured output | Typed report pass; deterministic safety fields remain authoritative |
| `src/agent/tools.py` | `@tool` lookups for history, applicability, part evidence | LangChain tools used by graph nodes to access structured records |
| `src/guardrails/checks.py` | `validate_report`, `reject_defer_request` | Citation minimum, escalation gates, no-defer enforcement |
| `src/mcp_server/server.py` | `@mcp.tool()` functions | Exposes read-only maintenance lookups over MCP |
| `src/audit/log.py` | audit query export | Provides a small audit access entry point |
| `data/mock/demo_data.json` | aircraft, engines, parts, bulletins, records | Synthetic seed dataset |
| `data/evaluation/ground_truth.json` | expected outcomes | Defines five known evaluation cases |
| `data/bulletins/FAA-AD-2026-04-09.pdf` | official three-page Federal Register AD | Primary source indexed by the PDF loader |
| `data/bulletins/FAA-AD-2026-04-09.md` | readable summary and citation link | Human-friendly source note |
| `data/bulletins/TRAINING-SB-001.md` | fictional bulletin format | Classroom-only loader and applicability example |

## 6. Technology stack: what, why, where

| Technology | Used in | Purpose in this project |
|---|---|---|
| Python | All `src/` files and `app.py` | Main application language; functions, types, data rules |
| Streamlit | `app.py` | Fast interactive interface for selection, scans, reports and review |
| SQLite | `src/repository/database.py` | Local relational tables for aircraft and audit records |
| Pydantic and optional PydanticAI | `src/schemas/models.py`, `src/agent/typed_report.py` | Validated report schema; optional structured-output agent |
| LangGraph | `src/agent/graph.py` | Ordered state machine, conditional escalation and review path |
| LangChain | `src/rag/retriever.py` | Document loader and chunk splitter interfaces |
| LangChain tools | `src/agent/tools.py` | Typed read-only lookups for history, applicability, and part status |
| ChromaDB | `src/rag/retriever.py` | Local vector similarity retrieval for bulletin chunks |
| MCP | `src/mcp_server/server.py` | Standard tool interface for external AI clients to request data |
| Guardrails | `src/guardrails/checks.py` | Code-level citations, escalation and no-defer rules |

No hosted LLM is required. Set `COMPLIANCE_REPORT_MODEL` and the selected provider's API key to enable the optional PydanticAI report pass. Deterministic rules remain authoritative and invalid or changed safety fields fall back to the original report. A production system would need independently verified primary sources, access control, validated policy and qualified oversight.

## 7. Python syntax you'll point out

- `def scan_aircraft(...):` defines a reusable function; the function returns one report.
- `list[dict]` is a type hint describing a list of dictionary records.
- `if ...:` selects a branch; indentation defines the branch body.
- `{...}` creates a dictionary; `[...]` creates a list; `{value for value in ...}` creates a set used for fast matching.
- `with connect() as db:` scopes a SQLite connection and commits/cleans up safely.
- `@mcp.tool()` is a decorator that registers a Python function as an MCP tool.
- `model_validate(...)` converts a plain database dictionary into a validated Pydantic model.
- `model_dump(mode="json")` serializes typed values such as enums and dates into JSON-compatible values.
- `try/except` handles optional retrieval dependency failures and uses the local fallback.

## 8. Data flow and database

SQLite tables: `aircraft`, `engines`, `parts`, `bulletins`, `maintenance_records`, `compliance_scans`, and `audit_logs`. The seed JSON is loaded only when the aircraft table is empty. The app's scan writes a JSON report row plus a `SCAN_CREATED` audit event. Review decisions update the report and add a separate review audit event. The MCP interface is read-only.

## 9. How to demo it (about 4 minutes)

1. Start with `streamlit run app.py`; point out that the FAA directive is real and the aircraft records are training data.
2. Scan `AIR-001`: show `NO MATCH` in the loaded documents. Explain that this does not prove fleet-wide compliance.
3. Scan `AIR-002`: show the configured overdue requirement and mandatory escalation.
4. Scan `AIR-003`: show `OPEN`, which illustrates why “not overdue” is not the same as complete.
5. Scan `AIR-005`: show `UNKNOWN` and escalation because its serial/evidence is incomplete.
6. Open Reports & audit; record a reviewer name, note, and decision. Show the persisted audit row.
7. Open Evaluation and click Run five-case evaluation; compare current results with the five expected scenarios.
8. In How it works, click “Demonstrate blocked defer request.” Explain that no code path can defer a required safety item.

## 10. Setup and troubleshooting

Python 3.11+ is recommended. Activate a virtual environment, install `requirements.txt`, and run Streamlit. On first launch SQLite is created and seeded automatically. If framework installation is unavailable, the current graph requires LangGraph and shows an install error; the rules and fallback retrieval are local and do not need model API credentials. Delete the generated demo database only if you intentionally want a clean reseed.

## 11. Limitations to say aloud

This is a classroom simulation, not an approved maintenance product. It loads one real FAA AD and one fictional SB format sample; the fleet identifiers, aircraft-to-part installations, cycles, and maintenance records are synthetic. The code does not establish that the loaded AD is the complete or latest set for any real aircraft. Current revisions, applicability, effectivity, jurisdiction, limits, supersedures, and record quality require authoritative procedures and qualified review. A human review record acknowledges a report; it does not approve an aircraft for operation.
