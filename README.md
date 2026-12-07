# GE Aviation Maintenance Compliance Agent (Project 46)

**Interactive demo (primary):** [Deploy / open in Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=Rayan-141/GE-Aviation-Maintenance-Compliance-Agent&branch=main&mainModule=app.py) · **Project page:** [GitHub Pages](https://rayan-141.github.io/GE-Aviation-Maintenance-Compliance-Agent/) · **Source:** [GitHub repository](https://github.com/Rayan-141/GE-Aviation-Maintenance-Compliance-Agent)

The Streamlit link opens the project’s prefilled deployment page. The first deployment must be completed by a GitHub repository admin in Streamlit Community Cloud; Streamlit then creates the permanent `*.streamlit.app` app URL. GitHub Pages hosts the static overview and links to the interactive Streamlit demo. For viva study, start with [`docs/VIVA_PREPARATION.md`](docs/VIVA_PREPARATION.md).

An educational prototype that compares **synthetic training-aircraft records** with one real, public FAA Airworthiness Directive (AD 2026-04-09) and one clearly fictional service-bulletin format example. It highlights a possible source match, cycle trigger, missing evidence, citation, escalation and human review. It is not an airworthiness or dispatch decision system.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Deploy online

### Streamlit Community Cloud (interactive app)

1. Open the [prefilled Streamlit deployment page](https://share.streamlit.io/deploy?repository=Rayan-141/GE-Aviation-Maintenance-Compliance-Agent&branch=main&mainModule=app.py).
2. Sign in with GitHub, select branch `main` and entrypoint `app.py`, then click **Deploy**.
3. Share the permanent app URL Streamlit gives you. GitHub updates will trigger app updates.

### GitHub Pages (static project overview)

The overview is in the root `index.html`. Pages is set to publish from the `main` branch root, so each push publishes the page automatically. The `.nojekyll` file tells Pages to serve the static files directly. The published page is [rayan-141.github.io/GE-Aviation-Maintenance-Compliance-Agent](https://rayan-141.github.io/GE-Aviation-Maintenance-Compliance-Agent/). It provides the primary Streamlit link and supporting links to the source, viva guide, walkthrough, and slides.

The first launch seeds `database/compliance_real_demo.db` from `data/mock/demo_data.json`. The FAA rule is real; the classroom SB example, aircraft registrations, installed-part records, cycle counts and maintenance records are synthetic training values. The **Run compliance scan** button creates a Pydantic-validated report and persistent audit entry. The app includes a report browser, source link, evaluation summary and reviewer controls.

## Architecture

```mermaid
flowchart LR
  U[Streamlit user] --> G[LangGraph workflow]
  G --> M[MCP tools]
  M --> D[(SQLite records)]
  G --> C[Deterministic applicability and status rules]
  G --> R[LangChain document retrieval]
  R --> V[(Chroma vector index)]
  C --> P[Pydantic report + guardrails]
  R --> P
  P --> A[Audit log + report browser]
  P --> H[Maintenance lead review]
```

Structured rules compare engine model, part number, affected serial number and sample cycle count against the loaded AD metadata. RAG finds supporting passages; it does not decide applicability. A matching sample beyond the configured trigger or missing critical data routes to mandatory escalation. Every report requires citations and human review. There is deliberately no defer/ignore action.

## Workflow

`load_aircraft → load_engine_config → check_applicable_bulletins → check_prior_compliance → identify_overdue → draft_compliance_report → (mandatory escalation when needed) → maintenance_lead_review → audit`

Statuses: `COMPLIANT` means no match in the loaded rule set or verified completion in the sample data; `OPEN` means the applicable sample item has not reached its configured trigger; `OVERDUE` means the sample cycles exceed the AD threshold or the recorded trigger event has occurred without completion; `UNKNOWN` means essential configuration/evidence is missing. These labels describe training scenarios, not an aircraft. `UNKNOWN` is never treated as compliant.

## Project map

| Path | Purpose |
|---|---|
| `app.py` | Streamlit dashboard and report browser |
| `src/schemas/models.py` | Pydantic Aircraft, Bulletin and ComplianceReport schemas |
| `src/repository/database.py` | SQLite schema, seed and persistence |
| `src/compliance/engine.py` | Deterministic applicability/status rules |
| `src/rag/retriever.py` | LangChain loading/chunking and Chroma retrieval (with simple local fallback) |
| `src/mcp_server/server.py` | Custom MCP server and read-only tools |
| `src/agent/graph.py` | LangGraph scan workflow and escalation branch |
| `src/agent/typed_report.py` | Optional PydanticAI structured report pass, guarded by deterministic output |
| `src/agent/tools.py` | LangChain tools for history, applicability and part status |
| `src/guardrails/checks.py` | Citation, escalation and unsafe-deferral checks |
| `src/audit/log.py` | Scan and review audit events |
| `data/mock/demo_data.json` | Five synthetic aircraft and evidence scenarios |
| `data/bulletins/` | Official three-page FAA AD PDF and summary; fictional SB format sample, clearly labeled |
| `data/evaluation/ground_truth.json` | Expected result per aircraft |
| `docs/` | Presentation, viva, walkthrough and bulletin format |

## RAG and integrations

When installed dependencies are available, LangChain's text loader and splitter prepare the FAA AD source summary and Chroma stores/searches it. The demo also has a dependency-light keyword retrieval path so the application can show evidence without API keys or a hosted model. The rules engine always controls the training-data result. No external LLM is required for the core demo.

The MCP server is a separate process exposing read-only aircraft, bulletin, maintenance-history and part-serial lookup tools. The Streamlit app uses the same repository/business functions locally; the MCP server demonstrates standardized external tool access. LangGraph is used for explicit workflow state and conditional escalation. An optional PydanticAI structured-output pass can be enabled with `COMPLIANCE_REPORT_MODEL`; without it, local Pydantic validation is used. In either mode, deterministic rules own status and escalation.

To enable the optional pass, set `COMPLIANCE_REPORT_MODEL` to a provider model such as `openai:<model-name>` and set that provider's API key in your environment. Leave both unset for the simple no-key classroom demo.

## Run the MCP server

```bash
python -m src.mcp_server.server
```

Connect using an MCP-compatible client over stdio. Tools are read-only. Do not connect this demo to operational records.

## Evaluation

The five ground-truth cases cover non-applicability by serial, a sample above the cycle threshold, an open item below the threshold, a fictional SB-format example, and missing serial/cycle data. The dashboard shows status accuracy and escalation recall. All aircraft and maintenance values are synthetic examples; the FAA AD facts and source are public FAA material.

## Safety and limitations

- The FAA AD source is real and linked. `TRAINING-SB-001` is fictional. Aircraft, registrations, installed-part records, cycles and maintenance history are synthetic.
- Not for real maintenance, airworthiness, dispatch, or deferral decisions.
- A single FAA AD is not a complete compliance corpus. Always check the current official FAA DRS/Federal Register documents and subsequent amendments before any real use.
- Human maintenance-lead review is required. Review approval records acknowledgement; it does not authorize maintenance or flight.
- No LLM is trusted to decide whether an item applies or is safe to defer.
- Production use would require validated authoritative sources, identity/access control, change management, rigorous verification and approval by qualified aviation personnel.

The optional PydanticAI path is disabled unless a model is configured. See [docs/CASE_STUDY_CHECKLIST.md](docs/CASE_STUDY_CHECKLIST.md) for a requirement-by-requirement status, and [docs/PROJECT_WALKTHROUGH.md](docs/PROJECT_WALKTHROUGH.md), [docs/PRESENTATION.md](docs/PRESENTATION.md), and [docs/VIVA.md](docs/VIVA.md) for the explanation material.
