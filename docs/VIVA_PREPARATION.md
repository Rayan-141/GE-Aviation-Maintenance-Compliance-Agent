# Viva Preparation — GE Aviation Maintenance Compliance Agent

Use this as a speaking guide. Keep answers short first; add the technical detail only if the examiner asks. The examples below refer to **synthetic training aircraft**. The FAA directive text is real, but this app is not an operational aviation system.

## 1. Memorize these three answers

### 20-second project introduction

“My project is an educational maintenance-compliance assistant. It compares a training aircraft’s engine, installed part, serial number, cycles, and maintenance record with loaded directive examples. It shows source evidence, reports a clear status, escalates overdue or incomplete cases for human review, and records scans in SQLite. The aircraft records are synthetic, so the app does not make real airworthiness decisions.”

### One-minute explanation

“The user selects one of five training aircraft in Streamlit and starts a scan. LangGraph runs named workflow steps. SQLite supplies the aircraft, engine, part, bulletin, and maintenance history. The deterministic compliance engine checks engine and part applicability, affected serial numbers, completion evidence, and the sample action trigger. LangChain document loading and retrieval provide supporting passages; retrieval does not decide the result. Pydantic validates the report, guardrails require citations and escalation for overdue or unknown cases, and the report is saved with an audit event. A maintenance lead can record a review. The demo includes a real public FAA AD, but the fleet and maintenance records are synthetic.”

### If asked “Is this AI, ML, or an LLM project?”

“It is an agentic-AI and RAG workflow demonstration. The core compliance decision is deterministic Python logic, not a trained ML model or an LLM decision. RAG retrieves source text. A PydanticAI structured-output step can optionally call a configured LLM, but it is off by default and cannot change safety-critical fields. The project contains no model training.”

## 2. Project introduction and case study answers

**What is the project?** An educational prototype that checks sample aircraft configuration and maintenance evidence against loaded directives, displays citations, and routes findings to human review.

**What is its main objective?** Demonstrate a faster, explainable way to organize applicability checks, evidence, overdue flags, escalation, and an audit trail.

**Why choose this project?** Aviation maintenance compliance is a clear safety-critical use case for retrieval, structured data, workflow orchestration, and strict human oversight. It also lets us demonstrate the syllabus concepts in one coherent application.

**What problem does it address?** Manually matching aircraft configurations and maintenance history to many technical documents can be slow and can make it difficult to find the applicable source and outstanding action.

**What is the given case study?** GE Aviation customers must track service bulletins and airworthiness directives against every aircraft engine and maintenance history. A missed mandatory action can create safety and operational consequences.

**What is an AD? What is an SB?** An Airworthiness Directive (AD) is issued by an aviation authority and may impose legally enforceable actions. A Service Bulletin (SB) is issued by a manufacturer; its legal effect depends on the applicable authority and rules. Never decide that an SB is mandatory from its title alone.

**What real data is included?** The project includes the public FAA AD 2026-04-09 PDF and its cited sections. The sample fleet, aircraft registrations, installed serials, cycles, and maintenance evidence are synthetic. `TRAINING-SB-001` is fictional training material.

**What is the proposed solution?** A small Streamlit application backed by SQLite, deterministic applicability/status rules, a LangGraph workflow, read-only MCP and LangChain tools, retrieval of source passages, typed reports, guardrails, and review/audit screens.

**Who are the intended users?** For this prototype: students, instructors, and reviewers demonstrating the workflow. In a real organization, qualified maintenance, engineering, and compliance staff might use an approved system, but this prototype is not approved for that purpose.

**What are the key features?** Aircraft selector; scan; source citations and excerpts; COMPLIANT/OPEN/OVERDUE/UNKNOWN states; mandatory escalation for overdue or unknown examples; report browser; human review fields; audit events; blocked defer demonstration; five-case evaluation; MCP lookup server.

**What makes it useful as a class project?** It connects RAG, agents/workflow, MCP, schema validation, guardrails, a relational database, a UI, an evaluation set, and a presentation into one explainable demonstration.

**Scope, advantages, and limitations?** The scope is a local educational demonstration with five synthetic examples, one public AD, and one fictional SB format sample. It is quick to run, inspect, and explain. It has a tiny source corpus, synthetic fleet data, simple local hash embeddings, no production access control/change control, and no approval for maintenance or flight decisions.

**Existing system versus proposed prototype?** Existing operators may use maintenance/engineering systems, records platforms, OEM portals, and human processes. This prototype demonstrates a possible way to connect document retrieval and record checks in a single review flow. It does not replace existing systems or prove they are inadequate.

**Expected outcomes?** A quick training-data status per aircraft, visible source evidence, overdue/unknown escalation, and a saved scan/review audit trail. The evaluation checks five known examples; it is not real-world safety validation.

**Real-world use cases (as a concept)?** Finding potentially applicable directives, locating maintenance evidence, flagging missing records, helping staff prioritize review, and maintaining a traceable review log. Any real use would require authoritative current sources, complete approved records, qualified oversight, validation, access controls, and regulatory approval as applicable.

## 3. Exact example logic and demo cases

For the loaded FAA AD example, the rule metadata contains affected GEnx models, part number `2357M35P02`, serials `TMT214T8`, `TMT214T9`, and `TMT218UA`, and the action trigger “next piece-part exposure or before exceeding 7,700 cycles since new,” whichever occurs first after the effective date. The source document controls; the app is only demonstrating those values against training rows.

| Training aircraft | Example input | Expected output | Simple explanation |
|---|---|---|---|
| AIR-001 | Matching engine/part; serial `TRAINING-SN-100` not in listed serial set | COMPLIANT / UI says **NO MATCH** | No match in the loaded rule set. This does not prove real fleet compliance. |
| AIR-002 | Listed sample serial; 7,701 cycles; no completion evidence | OVERDUE + escalation | Sample is beyond the configured 7,700-cycle trigger. Human review is required. |
| AIR-003 | Listed sample serial; 7,200 cycles; no completion evidence | OPEN | Trigger not reached in the training row; completion is not recorded. |
| AIR-004 | CFM56-7B training record matches fictional `TRAINING-SB-001` | OPEN | Shows the classroom bulletin-format path, not a real maintenance action. |
| AIR-005 | Engine/part appear relevant but serial and cycles are missing | UNKNOWN + escalation | Missing information must not be treated as compliant. |

**Four statuses:** `COMPLIANT` means either no applicable item exists in the loaded rule set or verified completion evidence exists. `OPEN` means an item appears applicable but the configured trigger is not yet reached and completion is not recorded. `OVERDUE` means the configured trigger has been reached without verified completion. `UNKNOWN` means required data is missing or inconsistent. In this demo, the UI label for a compliant aircraft with no matching bulletin is **NO MATCH** to avoid implying universal compliance.

### Four-minute demo script

1. Open **Aircraft scan** and explain the blue notice: the directive is real; the fleet records are examples.
2. Show AIR-001 and explain “NO MATCH” means no match in this small loaded set, not “the aircraft is safe.”
3. Select AIR-002, run the scan, and show OVERDUE, cited source, and escalation. Mention the sample has 7,701 cycles and no completion evidence.
4. Select AIR-003 and show OPEN at 7,200 cycles. Explain OPEN is not the same as complete.
5. Select AIR-005 and show UNKNOWN plus escalation because serial/cycle data is missing.
6. Expand **Show the matching source text** and **Technical report details** to show evidence and the typed report.
7. Open **Reports & audit**. Show the saved scan and, if time allows, enter reviewer ID and note before recording a review. A review record is acknowledgement, not flight authorization.
8. Open **Evaluation**, run the five examples, and explain the displayed status and escalation accuracy against `data/evaluation/ground_truth.json`.
9. Open **How it works** and click the defer demonstration. Explain the guardrail blocks the request.

### Presentation outline

1. Title and project purpose.
2. Manual compliance-tracking problem.
3. Case-study objectives and requirements.
4. Data scope: real FAA source, synthetic fleet, fictional SB sample.
5. Proposed architecture.
6. Workflow and rule logic.
7. Technology stack and why each part is used.
8. Guardrails, citations, escalation, and human review.
9. Five-case results and limits of evaluation.
10. Live application demo.
11. File/code tour and challenges.
12. Future improvements and conclusion.

The editable slides and speaker notes are in [`outputs/GE_Aviation_Maintenance_Compliance_Agent.pptx`](../outputs/GE_Aviation_Maintenance_Compliance_Agent.pptx). A slide-by-slide speaking outline is in [`PRESENTATION.md`](PRESENTATION.md).

## 4. Architecture and complete execution flow

```text
User → Streamlit app.py → LangGraph run_scan(aircraft_id)
                              ↓
                  read-only lookup tools → SQLite repository
                              ↓
             deterministic applicability/status rules
                    ↙                      ↘
        escalation branch when needed     document retrieval
                    ↘                      ↙
                 guardrails + Pydantic report
                              ↓
             save report + audit event in SQLite
                              ↓
                Streamlit shows result/review
```

1. `app.py` configures the page, initializes SQLite, gets bulletin metadata, and creates the four tabs.
2. The user selects an aircraft. The UI reads its configuration and displays an engine, part, serial, and cycles.
3. On **Run compliance scan**, the app calls `run_scan(selected_id)`.
4. LangGraph starts at `load_aircraft`; it gets the aircraft and history through a LangChain tool.
5. `load_engine_config` puts engine and installed-part records into graph state.
6. `check_applicable_bulletins` runs the deterministic engine and independently checks tool-based applicability. A disagreement raises an error instead of silently choosing one.
7. `check_prior_compliance` looks up related maintenance records and part status. The compliance engine checks evidence and sample triggers.
8. `identify_overdue` selects the escalation path if the report has flags or unknown/overdue items.
9. The escalation node ensures an escalation flag exists; then the draft node validates the report, optionally performs a PydanticAI formatting pass, and retrieves cited document passages.
10. The maintenance-lead node marks the hand-off point. It does not auto-approve anything; the reviewer uses the UI later.
11. The UI saves the report and `SCAN_CREATED` event to SQLite, then displays the status, details, citations, evidence, and JSON.
12. A reviewer can record APPROVED or REJECTED with a name and note; that updates the report and writes a separate audit event.

The graph stages are in [`src/agent/graph.py`](../src/agent/graph.py). In this implementation the mandatory escalation node runs **before** report drafting (`identify_overdue → mandatory_escalation → draft_compliance_report`). For non-escalated records, the route goes straight from identification to drafting.

## 5. Technology stack: what, why, where, trade-offs

| Technology | What it is / where used | Why it fits this demo | Trade-off / alternative |
|---|---|---|---|
| Python | Main language for UI, workflow, rules, tools, and persistence | Readable; strong AI/data ecosystem | Dynamic runtime errors are possible; Java/TypeScript are alternatives |
| Streamlit | Python framework for web UI (`app.py`) | Fast interactive selector, buttons, tables, expanders | Less control than a custom frontend; alternatives: React + API, Flask, Django |
| LangGraph | Graph workflow with nodes, state, and branches (`graph.py`) | Makes escalation path visible and explainable | Additional concepts/dependency; a plain Python function could serve a tiny linear flow |
| LangChain | Document loaders/splitter and tool wrappers (`retriever.py`, `tools.py`) | Standard interfaces for loading and retrieval tools | Framework changes/dependencies; custom Python/PDF parsing is an alternative |
| RAG | Retrieval-Augmented Generation / evidence retrieval (`retriever.py`) | Finds source passages to display beside a result | Retrieval may miss or rank text poorly; citations still need human checking |
| Chroma | Local vector database in the RAG path | Stores/searches chunks locally | Local hash embeddings are simplistic; alternatives include FAISS, pgvector, hosted vector stores, or keyword-only search |
| MCP | Model Context Protocol server (`mcp_server/server.py`) | Exposes read-only data lookups to compatible clients | A separate server process must be run/connected; REST or direct repository calls are alternatives |
| Pydantic | Python data validation (`schemas/models.py`) | Checks required fields, types, and allowed statuses | Adds schemas/dependency; dataclasses/manual validation are alternatives |
| PydanticAI | Optional structured LLM output (`agent/typed_report.py`) | Demonstrates typed model output with a controlled fallback | Requires provider/model credentials to activate; currently off by default; local Pydantic alone is the simpler path |
| SQLite | Embedded relational database (`repository/database.py`) | No separate DB server; convenient for one-machine demo and audit rows | Limited for high concurrency/distributed production; PostgreSQL is a common alternative |
| GitHub Pages | Static HTML overview (`index.html`) | Simple shareable landing page | Cannot run Python; Streamlit Community Cloud hosts the interactive app |

**How do components connect?** Streamlit calls Python functions; LangGraph calls tools and rules; repository functions issue parameterized SQL to SQLite; LangChain loads/searches documents; Pydantic validates reports; Streamlit renders the output. The MCP service exposes a separate interface to the same repository operations.

**What is the frontend and backend?** The frontend is the Streamlit user interface in `app.py`. The backend is Python code under `src/`: graph, tools, rules, schemas, database, retrieval, audit, and guardrails. SQLite is the data store.

## 6. AI, ML, LLM, RAG, and agent concepts

**Artificial intelligence (AI):** Broad field of systems that perform tasks usually associated with human reasoning. This project demonstrates a tool-using workflow and evidence retrieval.

**Machine learning (ML):** Algorithms learn patterns from example data. This project has **no training phase and no trained classifier**. Do not claim a predictive ML model.

**Large language model (LLM):** A model that generates text from learned patterns. The normal demo does not need an LLM or API key. If `COMPLIANCE_REPORT_MODEL` is set, PydanticAI may call a configured provider to return a typed copy of the report; safety fields are compared to the deterministic baseline and reverted if changed.

**RAG:** Search relevant source documents, retrieve a passage, and use it as context. Here, retrieval displays supporting bulletin text. It does not determine applicability or status.

**Embeddings:** Numeric vectors that represent text for similarity search. The demo's `LocalHashEmbeddings` maps tokens into a fixed-size vector using a deterministic hash-like rule. It is key-free and repeatable, but not a semantic model trained on language.

**Chunking:** Splitting long source documents into smaller, slightly overlapping pieces. `RecursiveCharacterTextSplitter` uses a 700-character chunk and 80-character overlap in this project.

**Agent:** A program that can select/use tools while following a workflow. Here LangGraph coordinates fixed steps; do not imply an unconstrained autonomous aircraft-maintenance agent.

**LLM hallucination:** Generated text that sounds plausible but lacks support. Retrieval and citations help a reviewer inspect sources; they do not guarantee truth. Deterministic rules, validation, and human review remain necessary.

**Prompt engineering:** Writing instructions to steer an LLM. Optional PydanticAI instructions tell the model to preserve a supplied report. Those instructions are not the compliance rule.

**Why combine RAG and rules?** Documents are unstructured text, while applicability and status need precise comparisons. Retrieval finds relevant passages; explicit rules make the sample decision inspectable. The two roles are kept separate.

### Companies with related public products; how to answer GE question

Publicly described aviation products cover adjacent capabilities. GE Aerospace describes a Records Management System for digitizing, indexing, archiving, searching, and integrating aircraft maintenance records. Airbus describes Skywise Fleet Performance for technical-operations data, reliability, and predictive maintenance. Boeing describes Insight Accelerator for predictive maintenance and AOG reduction. These examples show industry use of digital records, fleet analytics, and maintenance support; their published descriptions do not establish that any one product is identical to this student prototype.

**Does GE already have this?** Say: “GE Aerospace publicly offers digital aviation software, including a Records Management System for aircraft records. I cannot verify from public information that GE has this exact student-built agent, with this exact LangGraph/RAG workflow and rules. My project is a small educational demonstration, not a copy of or replacement for GE’s commercial products.”

Public references: [GE Aerospace Records Management System](https://www.geaerospace.com/systems/saas/records-management-system), [Airbus Skywise Fleet Performance](https://www.aircraft.airbus.com/en/services/enhance/skywise-digital-solutions/skywise-fleet-performance), [Boeing Insight Accelerator](https://services.boeing.com/maintenance/tech-ops/insight-accelerator). Product capabilities and offerings can change; describe only what those pages publicly claim.

## 7. Main algorithm and pseudocode

This is a rule-based matching algorithm plus a workflow graph; it is not a machine-learning classifier.

```text
load aircraft, engines, installed parts, bulletins, maintenance records
for each bulletin:
    compare affected engine models
    compare affected part numbers
    compare affected serial numbers
    if required serial/configuration data is missing:
        mark UNKNOWN; escalate if safety-critical
    else if a matching completed record has evidence:
        mark COMPLETE
    else if configured cycle/exposure trigger is reached:
        mark OVERDUE; escalate
    else:
        mark OPEN
choose final status: UNKNOWN > OVERDUE > OPEN > COMPLIANT
require citation; validate report; retrieve source text; show to human reviewer
```

The exact implementation is in [`src/compliance/engine.py`](../src/compliance/engine.py). It uses list/set membership and intersections. Sets make membership checks efficient on average, around O(1) for a lookup. For `B` bulletins, `P` parts, `E` engines, and `M` history records, the simple nested work is roughly O(B×(E+P+M)) in the worst case, with O(B+P+E+M) working data. The actual project has only two documents and five aircraft, so performance is not a design bottleneck. A database-indexed implementation or precomputed applicability map would suit larger data.

**Why precedence UNKNOWN then OVERDUE then OPEN?** If any necessary evidence is unknown, the overall result must not appear compliant or confidently overdue. Otherwise, an overdue finding takes precedence over an open one. If neither exists, an applicable but not-yet-due item remains OPEN; with no unresolved items, result is COMPLIANT.

**RAG search cost?** Chroma uses vector search over chunks; exact indexing/search cost depends on the vector index and corpus. The fallback scans text and scores keyword overlap, approximately linear in the total text scanned for this tiny dataset. Do not claim a specific latency guarantee.

## 8. Code and folder tour

```text
app.py                         Streamlit entry point and four UI tabs
src/
  agent/graph.py               LangGraph nodes, routing, run_scan()
  agent/tools.py               LangChain lookup tools
  agent/typed_report.py        Optional PydanticAI formatting + safe fallback
  audit/log.py                 Audit function export
  compliance/engine.py         Applicability and status rules
  guardrails/checks.py         Citation/escalation validation; reject defer
  mcp_server/server.py         Read-only MCP server and tools
  rag/retriever.py             Load, split, index, retrieve source passages
  repository/database.py       SQLite schema, seed, queries, report/review writes
  schemas/models.py            Aircraft, Bulletin, ComplianceReport schemas
data/
  mock/demo_data.json          Five synthetic aircraft/scenarios and two documents' metadata
  evaluation/ground_truth.json Expected status/escalation for five examples
  bulletins/                   FAA AD PDF+summary and fictional training SB
database/                      Generated local SQLite/Chroma files (not source of truth)
docs/                          Checklist, walkthrough, presentation and viva guides
outputs/                       Editable presentation deck
index.html                     Static GitHub Pages overview; Streamlit is primary CTA
requirements.txt               Python package list
```

### Which file executes first?

When you run `streamlit run app.py`, Streamlit executes `app.py`. It imports the project modules. On app startup, `repo.initialize_database()` creates tables and seeds the local SQLite database if needed. Clicking the scan button calls `run_scan()`, which builds and invokes the graph. The MCP server is separate and starts only when you run `python -m src.mcp_server.server`.

### Important code blocks and syntax

- `def function_name(...):` defines reusable behavior.
- `class ScanState(TypedDict, total=False):` describes the keys passed between graph nodes; `total=False` means not every key is required at every step.
- `list[str]`, `dict[str, Any]`, and `date | None` are type hints. `None` means a value may be missing.
- `@tool` and `@mcp.tool()` are decorators; they register Python functions with LangChain or MCP.
- `if/elif/else` chooses a path, such as escalating an overdue result.
- `for item in items` checks records one at a time.
- `{...}` creates a dictionary; `[...]` creates a list; `{x for x in values}` creates a set comprehension.
- `set(a).intersection(b)` returns values present in both sets; it is used for applicability matching.
- `f"...{value}..."` is an f-string that inserts a value into display text.
- `try/except` catches optional dependency/model errors and falls back safely.
- `with connect() as db:` scopes the SQLite connection/transaction.
- SQL uses `?` parameters, which keep values separate from SQL syntax and help prevent injection.
- `model_validate(data)` validates input; `model_dump(mode="json")` serializes a Pydantic model to JSON-compatible values.
- `StateGraph`, `add_node`, `add_edge`, and `add_conditional_edges` define the workflow graph.

### File-by-file explanation

- [`app.py`](../app.py): imports dependencies; configures Streamlit; initializes the DB; defines display/time/message helpers; builds tabs; shows aircraft configuration; invokes and saves scans; renders citations and evidence; browses/reviews reports; runs the five-case evaluation; explains workflow and offers the no-defer demo.
- [`src/agent/graph.py`](../src/agent/graph.py): `ScanState` is shared workflow state. `load_aircraft` obtains history; `load_engine_config` extracts engines/parts; `check_applicable_bulletins` compares independent lookup with rules; `check_prior_compliance` looks up records/status; `identify_overdue` chooses route; `mandatory_escalation` adds a required flag; `draft_compliance_report` validates, optionally formats, retrieves evidence; `maintenance_lead_review` is the hand-off; `build_graph` connects nodes; `run_scan` invokes it.
- [`src/compliance/engine.py`](../src/compliance/engine.py): loads typed aircraft/bulletin data; matches engine and part; handles serial unknown/match; checks evidence and cycles/exposure; assigns item lists/status; adds citation and summary; returns a typed report.
- [`src/schemas/models.py`](../src/schemas/models.py): enum limits status choices. `Aircraft`, `Bulletin`, and `ComplianceReport` define required fields and types. `Field` applies defaults and patterns; `ConfigDict(extra="forbid")` rejects unrecognized fields.
- [`src/repository/database.py`](../src/repository/database.py): sets repository/database paths; opens SQLite with row objects and foreign keys; creates tables; seeds JSON; reads aircraft/config/history; saves reports; lists reports/audit; updates human review.
- [`src/agent/tools.py`](../src/agent/tools.py): exposes history lookup, applicability lookup, and part status as LangChain tools.
- [`src/mcp_server/server.py`](../src/mcp_server/server.py): exposes list aircraft, get history, search bulletins, and part/serial lookup as read-only MCP tools. The app itself calls shared Python functions; this server is for an MCP-compatible client.
- [`src/rag/retriever.py`](../src/rag/retriever.py): loads text/PDF, splits it into chunks, makes deterministic local hash vectors, stores/searches with Chroma, filters hits by bulletin ID, and falls back to keyword-overlap retrieval if optional retrieval components fail.
- [`src/guardrails/checks.py`](../src/guardrails/checks.py): rejects reports missing source/regulation citations and rejects overdue/unknown reports without escalation; `reject_defer_request` always raises `PermissionError`.
- [`src/agent/typed_report.py`](../src/agent/typed_report.py): validates the deterministic report; if an environment model is configured, asks PydanticAI for a typed report; compares safety fields; returns the deterministic baseline on changes or errors.
- [`src/audit/log.py`](../src/audit/log.py): re-exports the repository audit listing function.
- [`src/mcp_server/__init__.py`](../src/mcp_server/__init__.py), `src/agent/__init__.py`, `src/audit/__init__.py`, `src/compliance/__init__.py`, `src/guardrails/__init__.py`, `src/rag/__init__.py`, `src/repository/__init__.py`, and `src/schemas/__init__.py`: mark folders as Python packages; schema init re-exports model types.
- [`requirements.txt`](../requirements.txt): lists dependencies. `.env.example` documents optional environment setup; no provider key is required for the base demo. `.gitignore` excludes local secrets, caches, databases, and generated files.
- [`index.html`](../index.html): GitHub Pages static page. It is not the Streamlit backend.
- `data/mock/demo_data.json`: initial structured training records. `database/compliance_real_demo.db` is generated from it and should not be edited as the canonical data.
- `data/evaluation/ground_truth.json`: expected outcomes used by the evaluation tab.
- `data/bulletins/FAA-AD-2026-04-09.pdf` and `.md`: official document and a short indexed summary. The PDF is the source; the summary is for demo retrieval.
- `data/bulletins/TRAINING-SB-001.md`: fictional classroom format example only.
- `docs/CASE_STUDY_CHECKLIST.md`, `docs/PRESENTATION.md`, `docs/PROJECT_WALKTHROUGH.md`, `docs/VIVA.md`, and this file: assignment map and explanation/study material.
- `outputs/GE_Aviation_Maintenance_Compliance_Agent.pptx`: editable slide deck with notes.

## 9. Database, inputs, outputs, and communication

**Database:** SQLite stores relational tables: `aircraft`, `engines`, `parts`, `bulletins`, `maintenance_records`, `compliance_scans`, and `audit_logs`. IDs such as `aircraft_id`, `engine_id`, and `bulletin_id` are primary keys. `engines`, `parts`, and `maintenance_records` refer to aircraft; maintenance records also refer to bulletins. `compliance_scans.report_json` stores the typed report serialized as JSON. Chroma is separate and stores text chunks/vectors for retrieval.

**Input:** chosen `aircraft_id`, plus seeded configuration, document metadata, cycles, and maintenance evidence. In the current UI the user selects a provided aircraft; they do not type an arbitrary serial or edit actual records.

**Output:** one `ComplianceReport`: scan ID/time, aircraft ID, status, applicable/completed/open/overdue/unknown bulletin IDs, escalation flags, citations, review fields, summary, and finding details. The UI also shows retrieved text and audit rows.

**Create/read/update/delete:** this project creates/seeds, reads, and updates report review status. It has no UI or repository method for deleting records. The MCP tools are read-only.

**How database connectivity works:** `connect()` opens `sqlite3.connect(DB_PATH)`, enables foreign keys, and sets `sqlite3.Row` results. Repository functions execute SQL with parameter placeholders. Context managers commit/close work. For Chroma, the retriever uses a persistent directory under `database/chroma`.

## 10. Evaluation and testing answers

**What is software testing?** Checking whether software behaves as required and handling invalid or edge inputs correctly.

**Unit testing:** testing one small function in isolation. **Integration testing:** checking that modules work together. **System testing:** checking the whole app as a user. **Functional testing:** checking a behavior against a requirement. **Regression testing:** checking that a later change did not break an earlier behavior.

**What did we actually check?** We exercised the app render, scan path, and five-case evaluation. The ground-truth evaluation covers nonmatch, overdue, open, fictional-SB open, and unknown/missing-data scenarios. A UI error (`NameError` in evidence rendering) was debugged by following the traceback and fixing variable scope/indentation; the app was rerun afterward without Streamlit exceptions.

**Is there a formal automated test suite?** No dedicated `tests/` or pytest suite is included. The five-case evaluation is an in-app behavioral check, not a complete independent safety test suite. Do not claim formal certification or 100% production correctness.

**Positive cases:** valid known aircraft; matching serial below configured threshold; matching serial beyond threshold; evidence-backed completion if added to a training record. **Negative/edge cases:** unknown aircraft ID; missing serial/cycles; missing evidence; no source match; missing source citation; overdue without escalation; invalid review decision; database or document unavailable.

**How to debug?** Read the exception name and traceback, find the first project file/line, inspect variable scope and data shape, make a small correction, then rerun the relevant path and evaluation. The recent `unique` NameError happened because evidence rendering referenced a dictionary outside the block where it was defined; it was fixed by defining/rendering it inside the evidence-present branch.

**Invalid input?** Unknown aircraft raises `ValueError`; invalid review decisions are rejected; missing report citations/escalation raise `ValueError`; defer attempts raise `PermissionError`. Optional RAG/model errors use a fallback; a core SQLite/schema issue may still stop a scan and needs correction.

## 11. Setup and live demonstration

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local address printed by Streamlit, usually `http://localhost:8501`. The main file is `app.py`; it imports and calls code in `src/`. `python -m src.mcp_server.server` starts the separate MCP stdio server. The optional PydanticAI model pass stays disabled unless `COMPLIANCE_REPORT_MODEL` and provider credentials are configured. Keep the no-key path for a simple presentation demo.

If app startup fails, check Python/dependency installation and the terminal traceback. If an evidence excerpt is absent, the item may have no applicable source or optional document retrieval may be using its fallback. If the source itself is unavailable, explain the fallback and do not invent a citation. Before presenting, open the app, run one overdue example, and ensure the report/audit tabs work.

## 12. Common technical viva questions

**What is an algorithm?** A finite sequence of steps to solve a problem. Our algorithm checks configuration, serial effectivity, completion evidence, trigger, status, citation, and escalation.

**What data structures are used?** Lists hold records and IDs; dictionaries hold JSON/database rows and graph state; sets perform fast membership/intersection checks; Pydantic objects represent validated domain data; SQLite rows represent stored records.

**Why use Pydantic instead of a plain dictionary?** It checks field types and allowed values, gives a clear report shape, and serializes consistently. A dictionary alone does not enforce the schema.

**Why LangGraph instead of one function?** A graph makes stages, shared state, and escalation routing explicit. A single function is simpler for a tiny linear job but less clear when branches and human hand-off are important.

**Why SQLite instead of MongoDB?** The sample data has clear relationships (aircraft→engine/part/history; report→audit), is local, and does not need a database server. MongoDB is an option for document-shaped flexible data; PostgreSQL is a stronger server database for concurrent production use.

**Why MCP?** It standardizes how a compatible client discovers and calls tools. The current web app does not depend on an MCP client; it calls the same repository functions locally.

**Why use citations?** Reviewers need to trace a finding to a specific source and section. Citations make evidence inspectable; they do not prove the source is current or the interpretation is correct.

**What is a primary key?** A unique row identifier, such as `aircraft_id`. **Foreign key?** A field linking one table to another, such as an engine row’s `aircraft_id`. **Schema?** The defined fields, types, and relationships for stored or validated data.

**What is a request-response cycle here?** A user click triggers a Streamlit rerun; the Python handler reads inputs and data, executes the scan, then Streamlit renders the result. This is not a separate REST API request in the current UI.

**Can many users use it?** Streamlit can serve multiple sessions, but the local SQLite file and demo’s data/update design are not load-tested or configured as a production multi-user system. A production version would need authentication, permissions, managed database, concurrency controls, monitoring, and audit governance.

## 13. Challenges, limitations, and future improvements

**Challenges solved:** making the workflow explainable; keeping source retrieval separate from compliance decisions; validating report shape; preventing missing evidence from silently becoming compliant; enforcing citation/escalation; handling optional RAG/LLM dependencies with fallbacks; fixing the evidence-rendering NameError.

**Current limitations:** only one real FAA AD and one fictional SB example; five synthetic aircraft; no authoritative full-document corpus or update monitor; local database; simple hash vectors; limited test set; no production identity/access controls; optional model disabled by default; no operational approval or flight authorization.

**Future scope:** approved and versioned directive/SB ingestion; source change/supersedure monitoring; robust human-reviewed applicability metadata; richer maintenance-history integrations; user roles and authentication; PostgreSQL and audit retention policy; security and performance reviews; independently designed unit/integration tests; evaluation over a larger independently labeled dataset; stronger embedding/reranking; deployment monitoring; formal aviation-domain validation by qualified personnel.

**How to scale?** Separate UI/API/workers, use managed PostgreSQL and vector service, index documents incrementally, cache immutable metadata, process large fleets in batches, and monitor latency/errors. Add access controls, source versioning, backup, audit retention, and validation before operational consideration.

**Commercial use?** The prototype cannot be commercialized as an operational decision tool as-is. It would require rights to technical data, approved authoritative source control, full regulatory analysis, qualified engineering ownership, cybersecurity, validation, documented change management, and applicable regulatory approval.

## 14. Comparison and “what if” questions

**Alternatives to this stack:** Flask/FastAPI or Django instead of Streamlit; plain Python instead of LangGraph; custom PDF parsing instead of LangChain; keyword/full-text search instead of vector retrieval; PostgreSQL instead of SQLite; REST instead of MCP; dataclasses instead of Pydantic; FAISS or pgvector instead of Chroma.

**What if RAG is removed?** Rule status can still be computed from structured metadata, but retrieved source passages are no longer shown. **What if LangGraph is removed?** A Python function can still run the rules, but explicit workflow routing is lost. **What if MCP is removed?** Streamlit can still work because it calls repository functions directly, but external MCP clients lose the standard tool interface. **What if Pydantic is removed?** The app could use dictionaries, but field/type checks become weaker. **What if SQLite is removed?** Another repository backend is needed; otherwise there is no persistence. **What if the LLM is unavailable?** The normal demo works; even in optional mode, the typed-report function falls back to the deterministic report.

**Why not use only an LLM?** An LLM can misread conditions or invent conclusions. Exact applicability and trigger checks are better represented as explicit rules, with source text shown for human review.

**Why not use only rules?** Rules decide status reliably from structured fields, but retrieval helps show the reviewer the document passage and citation. Both roles are useful in the demo.

## 15. Contribution and conclusion

For “What was your contribution?”, answer truthfully about your own work. A safe project-focused answer is: “I developed the prototype that connects a Streamlit UI, Python compliance rules, LangGraph workflow, document retrieval, Pydantic schemas, SQLite persistence, and MCP lookups. I also prepared the five-case evaluation and presentation materials.” If you worked with a team, explain which parts you personally implemented and which were collaborative; do not claim work you did not do.

**What did you learn?** “I learned how to split a project into UI, data, rules, workflow, and validation layers; how RAG can provide evidence without deciding the answer; how typed models and guardrails make outputs easier to inspect; and why uncertain safety cases need human review.”

**Conclusion:** “This project demonstrates an explainable compliance-review workflow using real public source text and synthetic training records. It connects document retrieval, deterministic checks, agent workflow, tools, schemas, guardrails, and audit logging. Its main lesson is that AI should support evidence review, while explicit rules and qualified humans retain authority in a safety-critical domain.”

## 16. Source references for the viva

- Official FAA AD source link and summary: [`data/bulletins/FAA-AD-2026-04-09.md`](../data/bulletins/FAA-AD-2026-04-09.md).
- Complete case-study checklist: [`CASE_STUDY_CHECKLIST.md`](CASE_STUDY_CHECKLIST.md).
- Existing technical Q&A: [`VIVA.md`](VIVA.md).
- Code walkthrough: [`PROJECT_WALKTHROUGH.md`](PROJECT_WALKTHROUGH.md).
- Presentation outline and slide script: [`PRESENTATION.md`](PRESENTATION.md).
- GE Aerospace Records Management System: [official product page](https://www.geaerospace.com/systems/saas/records-management-system).
- Airbus Skywise Fleet Performance: [official product page](https://www.aircraft.airbus.com/en/services/enhance/skywise-digital-solutions/skywise-fleet-performance).
- Boeing Insight Accelerator: [official product page](https://services.boeing.com/maintenance/tech-ops/insight-accelerator).
