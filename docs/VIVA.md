# Technical viva: concise answers

For the full question-by-question project, case-study, code, architecture, AI/RAG/LLM, testing, database, comparison, and demonstration guide, see [VIVA_PREPARATION.md](VIVA_PREPARATION.md). This file is a shorter quick-reference Q&A.

## Project and aviation context

**What problem does the project address?** It demonstrates a way to organize aircraft configuration, bulletin applicability, maintenance evidence, status flags, citations, and review audit records.

**What is an SB? What is an AD?** A Service Bulletin is issued by a manufacturer. An Airworthiness Directive is issued by an aviation authority and can impose legally enforceable requirements. A bulletin's legal status must not be guessed from its title; applicable current rules and authoritative records matter. This project uses one real public FAA AD and one fictional classroom SB format example.

**Can the application say the aircraft is safe to fly?** No. The project includes one real public FAA directive, but its five aircraft, installations, cycles and histories are synthetic. It cannot determine airworthiness, authorize dispatch, or advise maintenance deferral.

**What real aviation data did you use?** FAA AD 2026-04-09, published in the Federal Register on February 24, 2026. It identifies certain GEnx models, part number 2357M35P02, three serial numbers, and an action trigger of next piece-part exposure or before exceeding 7,700 cycles since new, whichever occurs first after the effective date. Our sample fleet rows are synthetic.

## AI, LLM, RAG, and LangChain

**What is an LLM?** A large language model predicts and generates text from learned patterns. It can explain text but can also make unsupported statements.

**What is hallucination?** A plausible-sounding output that is unsupported or false. Retrieval and citations help ground explanations but do not guarantee correctness.

**What is RAG?** Retrieval-Augmented Generation: find relevant external passages and provide them as context for an answer. Here it finds bulletin excerpts; structured rules still decide applicability and status.

**What are embeddings?** Numeric vectors that represent text features so similar passages can be searched by vector distance. The demo uses deterministic local hash vectors to avoid API keys; this is not a production-grade embedding model.

**What is chunking?** Splitting long documents into smaller overlapping sections so search can return a focused passage instead of an entire document.

**What is a vector database?** A store optimized to index vectors and retrieve nearby vectors. Chroma stores the demo's document chunks for similarity search.

**What does LangChain do here?** Its document loader and text splitter prepare bulletin documents; its Chroma integration supports retrieval. It is not the compliance authority.

**Does RAG guarantee no hallucinations?** No. We require source citations, keep deterministic rule outcomes separate, and show the source excerpt for human review.

## MCP

**What is MCP?** Model Context Protocol, a standard interface through which an AI client can discover and call tools or access context exposed by a server.

**What is a tool?** A callable operation with a defined name, input, and output. This server provides aircraft list/history, bulletin search, and part serial lookup.

**Why MCP instead of direct database calls?** The app uses repository calls internally, while MCP allows an external compatible client to use the same data operations through a standard boundary. The server tools are read-only.

## LangGraph and agents

**What is LangGraph?** A graph-based orchestration library. Nodes run functions; edges determine what runs next; shared state carries the data.

**Why not a single Python function?** A linear function can work for a small demo, but a graph makes workflow stages, branching, and required escalation explicit and inspectable.

**What triggers escalation?** A configured overdue item or unresolved/unknown condition triggers the conditional edge. The report must have a source citation for each applicable item and a human review state.

**Is the agent autonomous?** No. It runs a defined workflow and produces a draft finding for a human reviewer. It cannot approve maintenance or flight.

## Pydantic, rules, and safety

**Why Pydantic instead of a dictionary?** Dictionaries accept arbitrary shape. Pydantic checks required fields, types, and allowed values and provides safe serialization.

**Why is applicability deterministic?** Engine-model and part-number matching is explicit and inspectable. Free-form model judgment is too difficult to audit for this task.

**What does UNKNOWN mean?** The evidence or configuration is incomplete or inconsistent. Unknown does not mean compliant.

**How do you distinguish OPEN from OVERDUE?** For this one AD demonstration, OPEN means the matched synthetic part is below 7,700 cycles with no recorded exposure after the effective date. OVERDUE means the sample cycles exceed 7,700 or a post-effective-date piece-part exposure is recorded without replacement evidence. Real determinations require complete approved records and full AD review.

**How are citations enforced?** `validate_report` checks that every possible match has a citation and that the citation includes 14 CFR 39.13. The displayed citation also identifies the AD, source file, and source sections.

**Does this use PydanticAI?** Yes, optionally. `src/agent/typed_report.py` defines a PydanticAI agent whose output type is `ComplianceReport`. It is disabled unless `COMPLIANCE_REPORT_MODEL` is configured, so the demo runs without an API key. The deterministic compliance result stays authoritative; if the model changes a safety-critical field or fails, the original validated report is used.

**Why is one service bulletin fictional?** Full GE service-bulletin documents are controlled technical publications and are not included as public operational source material here. The clearly labeled `TRAINING-SB-001` only demonstrates file loading, applicability, citation, MCP lookup, and the report flow; it is not a real GE publication or maintenance instruction.

**What is no-defer safety?** The code offers no defer/ignore function for required safety findings. The demonstration button calls a guardrail that raises `PermissionError`.

## Database and UI

**Why SQLite?** It is a lightweight relational database in one local file, with no separate server to configure. It stores records, reports, and audit events.

**What is a primary key?** A field (or group of fields) uniquely identifying a row, such as `aircraft_id` or `bulletin_id`.

**What does Streamlit do?** It turns Python code into an interactive web interface. In this project it lets a user select an aircraft, scan it, browse reports, record review, and inspect evaluation.

**What is an audit trail?** A chronological record of actions and outcomes. This demo stores scan creation and reviewer decisions in `audit_logs`.

## Evaluation and limitations

**How do you evaluate it?** Click **Run five-case evaluation** to compare current graph results for five synthetic aircraft with `ground_truth.json`. The dashboard reports status and escalation accuracy. This score only describes the classroom examples.

**What is escalation recall?** Of the expected escalation cases, the fraction the system actually escalated. For a safety-oriented prototype, missing an expected escalation is a critical failure.

**What happens if records are missing?** The result is UNKNOWN when missing data prevents reliable confirmation; unresolved uncertainty is escalated for review.

**What are the main limitations?** One AD rather than a complete directive corpus; synthetic fleet/installations/cycles/history; simple local demo embeddings; no live source synchronization, user authentication, or qualified aviation approval. It is not suitable for real maintenance decisions.

## Code-specific prompts

**Where is the status logic?** `src/compliance/engine.py`, function `scan_aircraft`.

**Where is the graph?** `src/agent/graph.py`, function `build_graph`.

**Where are the schemas?** `src/schemas/models.py`.

**Where is the MCP server?** `src/mcp_server/server.py`; functions decorated with `@mcp.tool()` are exposed tools.

**Where is the UI?** `app.py`.

**What does `if`, `for`, and `with` do?** `if` chooses a branch, `for` repeats over a sequence, and `with` manages a resource such as a database connection and ensures cleanup.
