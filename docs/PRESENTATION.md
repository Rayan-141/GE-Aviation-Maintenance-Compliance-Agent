# Presentation guide

This guide follows the 13-slide PowerPoint in `outputs/GE_Aviation_Maintenance_Compliance_Agent.pptx`. Each slide also contains speaker notes.

## 1. Maintenance Compliance Agent

**Say:** “This project demonstrates a workflow that compares aircraft configuration and maintenance records with technical source documents, shows evidence, and routes uncertain or overdue examples to human review.”

## 2. The problem

**Say:** “Manual tracking makes it difficult to check applicability, maintenance evidence, and due triggers consistently across many aircraft.”

## 3. Official FAA source

**Say:** “The FAA AD is real. It applies to specified GEnx engine models and affected HPC stage 5 blisk serials. Its action trigger is next piece-part exposure or before exceeding 7,700 cycles since new, whichever occurs first after the effective date. The official document controls.”

## 4. Data and scope

**Say:** “The FAA AD is official. TRAINING-SB-001 is a fictional format example because an approved GE service bulletin is not included. Aircraft, registrations, installed parts, cycles, and histories are synthetic.”

## 5. Applicability and status logic

**Say:** “The rules compare engine model, part number, serial number, completion evidence, and the applicable trigger. Missing information becomes UNKNOWN; the system does not assume it is compliant.”

## 6. LangGraph workflow

**Say:** “LangGraph runs named steps in order. Overdue or unknown cases take a mandatory escalation path before the report goes to human review and audit.”

## 7. Technology stack

**Say:** “Streamlit is the interface. LangGraph controls workflow. LangChain loads and retrieves documents. MCP exposes read-only lookups. Pydantic validates the report, with optional PydanticAI structured output. SQLite stores records and audit events. Deterministic rules decide status.”

## 8. Guardrails

**Say:** “Possible matches require source citations, AD matches require a regulation citation, overdue and unknown cases require escalation, and defer requests are blocked. Human review is recorded but does not authorize flight.”

## 9. Five-case evaluation

**Say:** “The five examples cover no affected serial, overdue, open, a fictional SB example, and missing evidence. The current workflow matched all five supplied ground-truth statuses and expected escalation flags. This is only a classroom demonstration.”

## 10. Live demonstration

**Say:** “I’ll select AIR-002, show its synthetic engine, part, serial, and 7,701 cycles, run the scan, then inspect its source citation and escalation. I’ll also show the report browser, audit event, blocked defer, and evaluation button.”

## 11. Code tour

**Say:** “`app.py` is the UI. `src/agent/graph.py` runs the state machine. `src/agent/tools.py` defines lookups. `src/compliance/engine.py` contains rule logic. `src/schemas/models.py` defines typed data. `src/guardrails/checks.py` enforces report checks. `src/repository/database.py` stores reports and audit events.”

**Syntax:** `def` defines a function, `if` selects a branch, `for` loops over records, `list[str]` is a type hint, and decorators such as `@tool` register a function with a framework.

## 12. Quick viva answers

**RAG:** “It retrieves source passages to support an answer. Here it finds evidence; it does not decide applicability.”

**MCP:** “It is a standard way for compatible clients to discover and call tools.”

**LangGraph:** “It represents the scan as named steps and explicit branches.”

**PydanticAI:** “It is optional. If configured, it returns a typed report. The deterministic result remains authoritative.”

## 13. Conclusion

**Say:** “The project connects source retrieval, structured checks, escalation, and audit into an explainable review workflow. It is not a real maintenance, airworthiness, dispatch, or deferral system.”

## Source

The official directive is [FAA AD 2026-04-09 in the Federal Register](https://www.govinfo.gov/content/pkg/FR-2026-02-24/pdf/2026-03613.pdf). `TRAINING-SB-001` is invented classroom material and is not an approved maintenance instruction.
