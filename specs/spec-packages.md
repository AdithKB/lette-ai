# Lette AI Spec Packages

## Purpose
This document defines the implementation packages for Lette AI across:

1. Foundation capabilities in [`kitty-specs/001-lette-ai-inbox-triage-mvp/spec.md`](/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/spec.md)
2. Product functionality in [`specs/desired-functionality.md`](/home/maksym/Work/proj/lette_challenge/specs/desired-functionality.md)

It is the single implementation map for what gets built, in what priority, and what can run in parallel.

## Priority Levels
1. `P0` Critical path. Required for a working end-to-end MVP foundation and triage flow.
2. `P1` Product-complete PoC. Required to satisfy desired operational behavior and UX.
3. `P2` Post-PoC extension. Valuable but intentionally deferred.

## Parallel Implementation Groups

### Group A: Foundation Platform (`P0`)
This group establishes stable contracts and infrastructure. Most of it is sequential, with test harness and API stubs able to start early.

| Package ID | Priority | Package | Scope | Depends On |
| --- | --- | --- | --- | --- |
| A1 | P0 | Runtime and local stack | FastAPI app skeleton, Docker Compose, env contract, health/readiness endpoints. | None |
| A2 | P0 | Domain schema and migrations | SQLAlchemy models for property/unit/person-org/lease/message/thread/case/document/assessment/recommendation/override/audit + Alembic. | A1 |
| A3 | P0 | Typed contracts baseline | Pydantic request/response models for API and workflow boundaries; no freeform contracts by default. | A1 |
| A4 | P0 | Dataset ingestion | Repeatable ingestion of `proptech-test-data.json` into normalized schema. | A2, A3 |

### Group B: Core Backend Lanes (`P0`, parallel after A2+A3)
These lanes should be executed in parallel by separate owners once schema and typed contracts exist.

| Package ID | Priority | Package | Scope | Depends On |
| --- | --- | --- | --- | --- |
| B1 | P0 | API contract and endpoints | HTTP endpoints for queue, case, thread, entity, document, override, status updates, ingestion trigger, OpenAPI stability. | A2, A3, A4 |
| B2 | P0 | AI triage workflow v1 | LangGraph/LangChain flow for sender role classification, intent/topic extraction, urgency/risk scoring, rationale, and recommended next actions. | A2, A3, A4 |
| B3 | P0 | Assessment persistence and audit events | Store evidence-linked assessments/recommendations/overrides and event ordering for audit retrieval. | A2, A3, B1, B2 |
| B4 | P0 | Developer observability | LangFuse tracing across workflow runs, model/tool calls, failures, and correlation IDs. | B2 |
| B5 | P0 | Integration test harness | Pytest integration tests for startup, migration, ingestion, API retrievals, workflow run, override persistence, audit retrieval. | A1, A2, A3 |

### Group C: Operations UX and Collaboration (`P1`, parallel after B1+B3)
Frontend and workflow collaboration features for daily property manager operations.

| Package ID | Priority | Package | Scope | Depends On |
| --- | --- | --- | --- | --- |
| C1 | P1 | Dashboard and triage queue UI | Polished case inbox/triage queue UX that reflects urgency and operational status. | B1, B3 |
| C2 | P1 | Thread and case timeline view | Unified context pane with message history, lease/payment/maintenance context, prior actions, evidence, and reasoning. | B1, B3 |
| C3 | P1 | Entity pages | Tenant/lease/property/unit/contractor/landlord pages with communication history, facts, linked docs, linked cases. | B1, B3 |
| C4 | P1 | Handoff workflow | Assignment, notes, and status transitions (`new`, `in-progress`, `waiting`, `resolved`) for team coordination. | B1, B3 |
| C5 | P1 | Exception review UX | Review queue for low-confidence and ambiguous outputs with approve/edit/reject/override actions. | B1, B3 |
| C6 | P1 | Priority queue semantics | Queue ordering and filters for urgency, legal risk, aging, unanswered items, SLA risk, property, sender role, topic, status. | B1, B2, B3 |

### Group D: Trust, Controls, and Policy (`P1`, parallel after B2+B3)
Governance and guardrail capabilities that make AI behavior operationally safe and explainable.

| Package ID | Priority | Package | Scope | Depends On |
| --- | --- | --- | --- | --- |
| D1 | P1 | End-user AI transparency | Every AI response explicitly identifies AI and explains reasoning + memory/context references in natural language. | B2, B3 |
| D2 | P1 | Human-in-the-loop and autonomy control | Owner-configurable approval/edit/reject/override policy and model autonomy level by action type/risk tier. | B1, B3 |
| D3 | P1 | SOP/templates/playbooks engine | Issue-type playbooks and response templates, with structured application in recommendations and responses. | B2, B3 |
| D4 | P1 | Policy compliance checks | Detect and warn when recommendations/responses violate lease terms, SOP rules, or policy constraints. | D3, B2, B3 |
| D5 | P1 | Portfolio configuration | Per-property/per-client configuration for urgency thresholds, SLAs, escalation chain, and communication policy/tone. | B1, B2, D2 |

### Group E: Knowledge and Advanced Intelligence (`P1/P2`, parallel after B2+B3)
Document-grounded reasoning and advanced quality improvements.

| Package ID | Priority | Package | Scope | Depends On |
| --- | --- | --- | --- | --- |
| E1 | P1 | Document ingestion and linking | Upload/support for PDF, DOCX, Markdown, extraction pipeline, and links to entities/cases/threads. | A2, A3, B1 |
| E2 | P1 | Document and memory grounded Q&A | Answer operational questions from linked documentation and historical memory context. | E1, B2, B3 |
| E3 | P1 | Missing-information detection | Identify missing fields/context and generate follow-up clarification questions to unblock action. | B2, B3 |
| E4 | P2 | Contradiction detection | Detect conflicts against lease terms, known facts, and prior commitments in history. | B2, B3, D4 |
| E5 | P1 | Contractor-first context support | Contractor entities as first-class with retained context/history and linked jobs for triage decisions. | A2, B1, B2 |
| E6 | P1 | Agent robustness and escalation fallback | Best-effort answering behavior; if answer is impossible, escalate to manager/owner rather than hard refusal. | B2, D1 |

### Group F: Release Gates and Measurement (`P0/P1/P2`, continuous in parallel)
Cross-cutting quality gates and outcomes tracking.

| Package ID | Priority | Package | Scope | Depends On |
| --- | --- | --- | --- | --- |
| F1 | P0 | Foundation NFR gates | Boot time, migration reliability, ingestion speed, typed validation failures, API responsiveness, trace completeness. | A1-A4, B1-B5 |
| F2 | P1 | Product acceptance gates | End-to-end tests for queue semantics, exception flow, transparency behavior, SOP/policy checks, doc-grounded answers. | C1-C6, D1-D5, E1-E6 |
| F3 | P2 | Success metrics instrumentation | Instrument and report triage time, time-to-first-action, correct-priority rate, SLA misses, user trust score. | C1-C6, D1-D5 |

## Recommended Execution Order
1. `P0` delivery: Group A + Group B + F1
2. `P1` delivery (parallel lanes): Group C + Group D + Group E(`E1`,`E2`,`E3`,`E5`,`E6`) + F2
3. `P2` delivery: Group E(`E4`) + F3

## Parallelization Plan
1. After `A2` and `A3` are stable, execute `B1`, `B2`, and `B5` in parallel.
2. Execute `B4` in parallel with `B1` once `B2` has a runnable path.
3. Once `B1` and `B3` stabilize contracts, execute `C1` through `C6` in parallel.
4. Execute `D1`, `D2`, and `D3` in parallel, then `D4`, then `D5`.
5. Execute `E1`, `E3`, and `E5` in parallel; execute `E2` after `E1`; execute `E6` after `D1`; execute `E4` last.
6. Run `F1` continuously during `P0`, `F2` during `P1`, and `F3` in `P2`.

## Coverage Map (Functionality to Packages)

| Functionality | Package(s) |
| --- | --- |
| Sender resolution and role classification | B2 |
| Thread/context linking and persistent memory use | B2, C2, E2 |
| Case inbox and issue grouping | B1, C1 |
| Timeline/context view | C2 |
| Intent/topic/structured extraction | B2 |
| Urgency and risk scoring | B2, C6 |
| Recommended next actions | B2, B3 |
| Frontend dashboard quality | C1 |
| Entity pages | C3 |
| End-user AI transparency | D1 |
| Explainability/auditability | B3, C2, D1 |
| Confidence and exception review | C5, D2 |
| Human-in-the-loop controls | D2, C5 |
| Queue prioritization and filters | C6 |
| Handoff and collaboration | C4 |
| Documentation upload and use | E1, E2 |
| SOP/templates/playbooks | D3 |
| Portfolio configuration | D5 |
| Contractor support | E5 |
| Missing-information detection | E3 |
| Contradiction detection | E4 |
| Policy compliance checks | D4 |
| Autonomy/agency configuration | D2, D5 |
| Audit trail for recommendations/overrides/actions | B3 |
| Developer observability | B4 |
| Agent robustness and escalation | E6 |
| FastAPI/Postgres/SQLAlchemy/Alembic/LangGraph/LangFuse/Pytest stack | A1, A2, B2, B4, B5 |
| Stable HTTP contracts for frontend | B1, A3 |
| Docker-based local development | A1 |
| Integration-test-first boundary validation | B5, F1, F2 |

## Explicitly Deferred (`P2`)
1. Production-grade multi-tenant security isolation.
2. RBAC and advanced admin tooling.
3. Notification system and complex operational tooling.
4. Global search across all entities/messages/documents.
5. External PMS/CRM/email/SMS/calendar/vendor integrations.
6. Reporting consoles and evaluation/replay tooling.
7. Data retention/redaction and production compliance hardening.
