# LETTE AI — Final Product Requirements Document

> **What is this document?** This is your single source of truth. It merges the business
> requirements (what the product does) with the technical architecture (how it's built)
> into one beginner-friendly blueprint. Every coding decision you make should trace back
> to something written here.

---

## Table of Contents

1. [The Problem We're Solving](#1-the-problem-were-solving)
2. [How Our Architecture Solves It](#2-how-our-architecture-solves-it)
3. [The Four "Wow Factor" Features](#3-the-four-wow-factor-features)
4. [Pydantic Schemas (The Contract)](#4-pydantic-schemas--the-contract)
5. [Desired Functionality (Full Feature Map)](#5-desired-functionality--full-feature-map)
6. [MVP Functional Requirements](#6-mvp-functional-requirements)
7. [90-Minute Build Plan](#7-90-minute-build-plan)
8. [Design Principles](#8-design-principles)
9. [Success Metrics](#9-success-metrics)
10. [Out of Scope for PoC](#10-out-of-scope-for-poc)

---

## 1. The Problem We're Solving

Property managers receive a flood of communication from tenants, landlords, contractors,
and prospects — emails, SMS, portal notes, call transcripts — all in messy, unstructured
formats. This causes three operational failures:

1. **Missed issues:** Important problems (burst pipes, legal deadlines) get buried.
2. **Wasted time:** Managers spend more time *understanding* a message than *acting* on it.
3. **Inconsistent responses:** Different managers handle the same issue differently, leading
   to poor tenant and owner experience.

### Who is our user?

The **Property Manager** — the person who opens their inbox every morning and needs to
decide: *what do I handle first, what does it mean, and what should I do about it?*

### What are their four core jobs?

| # | The manager's question | What Lette AI does |
|---|------------------------|-------------------|
| 1 | "What needs attention right now?" | Prioritized triage queue sorted by urgency and risk |
| 2 | "What does this message mean in context?" | Thread timeline with history, lease data, and AI reasoning |
| 3 | "What should I do next, and why?" | Actionable next-step recommendations with rationale |
| 4 | "Can the AI just handle the easy stuff?" | Mundane Question Auto-Responder for FAQ-type queries |

---

## 2. How Our Architecture Solves It

### The Stack (and *why* each piece exists)

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND (React + Vite)               │
│  Dashboard, Case Inbox, Triage Queue, Thread Timeline    │
│  Entity Pages, AI Reasoning Panel, Config Panel          │
└───────────────────────┬─────────────────────────────────┘
                        │  HTTP (JSON)
                        ▼
┌─────────────────────────────────────────────────────────┐
│                   BACKEND API (FastAPI)                   │
│  REST endpoints, request validation (Pydantic),          │
│  business logic, database access                         │
├─────────────────────────────────────────────────────────┤
│               AI ORCHESTRATION (LangChain)               │
│  Structured output chains, property knowledge base       │
│  injection, confidence scoring, tool calling             │
├─────────────────────────────────────────────────────────┤
│             OBSERVABILITY (LangFuse)                     │
│  Trace every LLM call, prompt, latency, cost             │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│                  DATABASE (PostgreSQL)                    │
│  Entities, threads, cases, audit log, knowledge base,    │
│  configuration, memory                                   │
└─────────────────────────────────────────────────────────┘

All services run locally via Docker Compose.
Tests run via Pytest.
```

### Why is the code split into Frontend and Backend?

> **Beginner explanation:** Think of it like a restaurant. The **React frontend** is the
> dining room — it's what the customer (property manager) sees and interacts with. The
> **FastAPI backend** is the kitchen — it does the actual work (talking to the AI, reading
> the database, computing urgency scores). They communicate by passing orders back and
> forth over HTTP, using JSON as the "order ticket" format.
>
> This split means:
> - The frontend can be redesigned without touching AI logic.
> - The backend can be tested independently (just send it JSON, check the response).
> - Multiple frontends (web, mobile, Slack bot) could use the same backend later.

### Where does LangChain fit in?

> **Beginner explanation:** LangChain sits *inside* the FastAPI backend. When a message
> arrives, FastAPI doesn't try to understand it directly — it hands the message to a
> **LangChain chain** (a pipeline of steps). That chain:
>
> 1. Injects relevant context from the **Property Knowledge Base** (lease terms, WiFi
>    passwords, building rules).
> 2. Sends a carefully structured prompt to the LLM (e.g., Claude or GPT-4).
> 3. Forces the LLM to respond in a **strict Pydantic schema** (structured JSON, not
>    free text) so the output is always parseable and predictable.
> 4. Returns the structured result to FastAPI, which stores it and serves it to React.
>
> **Why LangChain instead of raw API calls?** Because LangChain gives us
> `with_structured_output()`, which guarantees the LLM returns valid JSON matching our
> Pydantic model. Without it, you'd be parsing free-text responses and hoping they're
> formatted correctly — a recipe for demo-day crashes.

### Where does LangFuse fit in?

> LangFuse is a tracing/observability tool. Every time LangChain calls the LLM, LangFuse
> records what prompt was sent, what response came back, how long it took, and how much
> it cost. During the demo, if something goes wrong, you can open LangFuse and see
> *exactly* what the AI was thinking. It's your debugger for AI.

---

## 3. The Four "Wow Factor" Features

These are the features that differentiate Lette AI from a generic chatbot wrapper.
Each one should be **visible in the demo**.

---

### WOW 1: AI Autonomy Threshold (0.0 — 1.0)

**What it is:** A configurable slider (stored as a float from `0.0` to `1.0`) that
controls how much freedom the AI has to act without human approval.

**How it works:**

Every AI recommendation comes with a **confidence score** (0.0 to 1.0) generated by
the LLM as part of its structured output. The system compares this score against the
configured autonomy threshold:

```
if confidence >= autonomy_threshold:
    → AUTO-TRIAGE: AI classifies, prioritizes, and queues the action as "Ready"
    → Manager sees it in their queue with a green indicator
else:
    → HARD HALT: System stops and flags the item as "HUMAN REVIEW REQUIRED"
    → Item appears at the top of the queue with a red indicator
    → Manager must manually select an action from a dropdown before proceeding
```

**Why it's a "wow":** The evaluator can drag the slider during the demo:
- Set it to `1.0` → everything requires human review (maximum safety).
- Set it to `0.0` → everything auto-triages (maximum speed).
- Set it to `0.85` → the realistic sweet spot. Show a message that scores `0.84` and
  watch it hard-halt. Show one that scores `0.91` and watch it auto-triage.

**Where it lives:**
- **Frontend:** A slider in the Settings/Configuration panel.
- **Backend:** Stored in PostgreSQL `configuration` table. Read by the triage endpoint.
- **LangChain:** The confidence score is a required field in the Pydantic output schema.

---

### WOW 2: Property Knowledge Base Injection

**What it is:** Each property has a **knowledge base** — a collection of facts, documents,
and FAQs that the AI injects into its prompt context before processing any message
related to that property.

**Example knowledge base entries for "Riverside Apartments":**
- WiFi password: `riverside2024`
- Bin collection: Tuesday and Friday
- Emergency plumber: O'Brien & Sons, 01-555-0199
- Nearest Dunnes: 200m east on Main Street
- Security contact: Pat Murphy, ext. 401
- Lease standard clause: 30-day notice required for early termination

**How it works:**

1. When a message arrives, the system identifies which **property** it relates to.
2. Before calling the LLM, LangChain retrieves that property's knowledge base entries
   from PostgreSQL.
3. These entries are injected into the LLM prompt as grounding context.
4. The LLM can now answer property-specific questions accurately instead of guessing.

**Why it's a "wow":** During the demo, you can show a tenant asking "What's the WiFi
password?" and the AI answering it correctly *from the knowledge base*, with a citation
showing exactly which KB entry it used. Then show the same question for a different
property and get a *different* correct answer.

**Where it lives:**
- **Frontend:** A "Knowledge Base" tab on each Property entity page where managers can
  add/edit entries.
- **Backend:** `knowledge_base_entries` table in PostgreSQL, keyed to `property_id`.
- **LangChain:** Entries are fetched and injected into the prompt template as context.

---

### WOW 3: Mundane Question Auto-Responder

**What it is:** The system detects when a tenant is asking a simple, factual question
(WiFi password, bin day, contact info) and, if the answer exists in the Property
Knowledge Base, **auto-drafts a response** without requiring the property manager to
do anything.

**How it works:**

1. LangChain classifies the message intent. One possible intent is `mundane_question`.
2. If intent is `mundane_question` AND the knowledge base contains a matching entry AND
   confidence is above the autonomy threshold:
   - The system generates a friendly, professional auto-response.
   - The response is tagged with an AI disclosure: *"This response was generated by
     Lette AI using verified property information."*
   - The response cites which knowledge base entry it used.
3. If confidence is below threshold or no KB match exists → it escalates to the manager.

**Why it's a "wow":** This is the feature that shows *tangible time savings*. You can
tell the evaluator: "In a portfolio of 500 units, tenants ask the same 20 questions
repeatedly. This feature handles them instantly, 24/7, while the manager sleeps."

**Relation to the spec's Product Goal #5:** This directly fulfills the spec requirement
to *"answer mundane questions on the property manager's behalf, such as 'What is the
rent for this property?', 'What is the WiFi password?', 'Is there a Dunnes nearby?'"*

**Where it lives:**
- **Frontend:** Auto-responses appear in the thread timeline with a distinct visual
  style (e.g., a robot icon, lighter background) plus the AI disclosure text.
- **Backend:** A `/api/messages/process` endpoint that runs the LangChain chain and
  checks for the auto-response path.
- **LangChain:** The structured output includes `is_mundane_question: bool` and
  `auto_response_draft: Optional[str]`.

---

### WOW 4: RTB Compliance Audit Log

**What it is:** An immutable, append-only audit trail that records every AI-assisted
decision. "RTB" stands for **Residential Tenancies Board** — the Irish regulatory body
that adjudicates landlord-tenant disputes. If a tenant challenges a decision, this log
is the landlord's legal defence.

**What gets logged (every record):**

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique log entry identifier |
| `thread_id` | UUID | Which conversation thread triggered this |
| `timestamp_utc` | datetime | When the AI decision was made (ISO 8601) |
| `message_summary` | str | One-sentence distillation of the thread |
| `sender_role` | str | Classified role of the sender |
| `intent` | str | Extracted intent category |
| `urgency_level` | str | Critical / High / Medium / Low |
| `risk_tags` | list[str] | e.g., ["habitability", "legal"] |
| `confidence_score` | float | AI confidence (0.0 — 1.0) |
| `autonomy_threshold` | float | Threshold at decision time |
| `routing_decision` | str | `AUTO_TRIAGED` or `HUMAN_REVIEW_REQUIRED` |
| `recommended_action` | str | What the AI suggested |
| `human_override` | str or null | What the manager chose instead (if different) |
| `final_action_taken` | str | What was actually executed |
| `manager_id` | str or null | Who approved/overrode |

**Why it's a "wow":** No other hackathon team will have a compliance audit trail.
When the evaluator asks "What happens if a tenant disputes this?", you pull up the
audit log and show every decision, every confidence score, every human override,
all timestamped and immutable. This is enterprise-grade trust infrastructure.

**Where it lives:**
- **Frontend:** An "Audit Log" tab accessible from each thread/case and from a
  global audit view.
- **Backend:** `audit_log` table in PostgreSQL. INSERT-only (no UPDATE, no DELETE).
- **LangChain:** Every chain invocation writes an audit record after processing.

---

## 4. Pydantic Schemas — The Contract

> **Beginner explanation:** Pydantic schemas are Python classes that define the *exact
> shape* of your data. When you tell LangChain to use `with_structured_output(TriageResult)`,
> the LLM is *forced* to return JSON that matches this class. If it doesn't match, it
> errors — which is far better than silently returning garbage during a demo.
>
> These schemas are the **contract** between the AI layer and the rest of your app.
> The frontend trusts that the backend will always return data in this shape.
> The backend trusts that LangChain will always produce data in this shape.

### Core Triage Output Schema

This is the main schema returned by the LangChain triage chain. It represents the AI's
complete analysis of a single inbound message.

```python
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class SenderRole(str, Enum):
    """Who is sending this message? The AI classifies the sender into one of these roles."""
    TENANT = "tenant"
    LANDLORD = "landlord"
    CONTRACTOR = "contractor"
    PROSPECT = "prospect"
    INTERNAL_STAFF = "internal_staff"
    LEGAL_REGULATOR = "legal_regulator"
    UNKNOWN = "unknown"


class UrgencyLevel(str, Enum):
    """How urgent is this message? Drives queue sort order."""
    CRITICAL = "critical"   # Immediate action required (safety, legal deadline)
    HIGH = "high"           # Same-day action required
    MEDIUM = "medium"       # Action within 2-3 days
    LOW = "low"             # Informational or non-time-sensitive


class MessageIntent(str, Enum):
    """What is the sender trying to accomplish? Drives routing and auto-response logic."""
    MAINTENANCE_REQUEST = "maintenance_request"
    RENT_PAYMENT_ISSUE = "rent_payment_issue"
    LEGAL_COMPLIANCE = "legal_compliance"
    LEASE_QUESTION = "lease_question"
    MUNDANE_QUESTION = "mundane_question"       # WiFi, bins, contacts — auto-respondable
    COMPLAINT = "complaint"
    SCHEDULING = "scheduling"
    PROSPECT_INQUIRY = "prospect_inquiry"
    CONTRACTOR_UPDATE = "contractor_update"
    ESCALATION = "escalation"
    GENERAL_INQUIRY = "general_inquiry"


class RiskTag(str, Enum):
    """Risk categories that can be attached to a triage result."""
    HABITABILITY = "habitability"
    SAFETY = "safety"
    LEGAL = "legal"
    FINANCIAL = "financial"
    REPUTATIONAL = "reputational"


class RecommendedAction(BaseModel):
    """A single recommended next step for the property manager."""
    action: str = Field(
        description="What the manager should do, in one concrete sentence. "
                    "E.g., 'Dispatch emergency plumber to Unit 4B within 2 hours.'"
    )
    owner: str = Field(
        description="Who should execute this action. "
                    "E.g., 'Property Manager', 'Maintenance Team', 'Landlord'."
    )
    due_urgency: str = Field(
        description="When this should be done. "
                    "E.g., 'Within 2 hours', 'By end of business today', 'This week'."
    )


class TriageResult(BaseModel):
    """
    THE CORE SCHEMA. This is what LangChain returns for every processed message.

    Usage:
        from langchain_openai import ChatOpenAI  # or ChatAnthropic
        llm = ChatOpenAI(model="gpt-4o")
        structured_llm = llm.with_structured_output(TriageResult)
        result: TriageResult = structured_llm.invoke(prompt)
    """

    # --- Sender identification ---
    sender_name: str = Field(
        description="The name of the person or organization sending the message."
    )
    sender_role: SenderRole = Field(
        description="The classified role of the sender."
    )
    sender_confidence: float = Field(
        ge=0.0, le=1.0,
        description="How confident the AI is in the sender role classification."
    )

    # --- Property linkage ---
    property_name: Optional[str] = Field(
        default=None,
        description="The property this message relates to, if identifiable."
    )
    unit_identifier: Optional[str] = Field(
        default=None,
        description="The specific unit (apartment/house number), if mentioned."
    )

    # --- Intent and topic ---
    intent: MessageIntent = Field(
        description="The primary intent/purpose of this message."
    )
    topic_summary: str = Field(
        description="A one-sentence summary of what this message is about."
    )

    # --- Structured extraction ---
    extracted_dates: list[str] = Field(
        default_factory=list,
        description="Any dates or deadlines mentioned in the message."
    )
    extracted_amounts: list[str] = Field(
        default_factory=list,
        description="Any monetary amounts mentioned (e.g., '1200 EUR')."
    )
    extracted_entities: list[str] = Field(
        default_factory=list,
        description="Names of people, companies, or places mentioned."
    )

    # --- Urgency and risk ---
    urgency: UrgencyLevel = Field(
        description="The urgency level of this message."
    )
    risk_tags: list[RiskTag] = Field(
        default_factory=list,
        description="Applicable risk categories."
    )
    urgency_rationale: str = Field(
        description="Why this urgency level was assigned, referencing specific "
                    "parts of the message. This is shown to the property manager."
    )

    # --- Confidence (drives the Autonomy Threshold) ---
    overall_confidence: float = Field(
        ge=0.0, le=1.0,
        description="Overall confidence in this entire triage analysis. "
                    "This is the score compared against the AI Autonomy Threshold. "
                    "If this score >= threshold, the system auto-triages. "
                    "If below, the system halts for human review."
    )

    # --- Recommendations ---
    recommended_actions: list[RecommendedAction] = Field(
        description="Ordered list of recommended next steps for the manager."
    )

    # --- Mundane question auto-response ---
    is_mundane_question: bool = Field(
        default=False,
        description="True if this is a simple factual question answerable from "
                    "the property knowledge base (WiFi, bins, contacts, etc.)."
    )
    auto_response_draft: Optional[str] = Field(
        default=None,
        description="If is_mundane_question is True, this contains a pre-drafted "
                    "response for the tenant. Must include AI disclosure statement."
    )
    knowledge_base_citations: list[str] = Field(
        default_factory=list,
        description="Which knowledge base entries were used to generate the response."
    )

    # --- Explainability ---
    reasoning: str = Field(
        description="Natural language explanation of the AI's full reasoning process. "
                    "Shown to the property manager under 'Why did the AI decide this?'"
    )
    evidence_snippets: list[str] = Field(
        default_factory=list,
        description="Direct quotes from the original message that support the analysis."
    )
    memory_references: list[str] = Field(
        default_factory=list,
        description="References to prior context the AI used (past messages, lease "
                    "terms, previous complaints, etc.)."
    )

    # --- Contradiction / missing info detection ---
    contradictions_detected: list[str] = Field(
        default_factory=list,
        description="Any conflicts between this message and known facts, lease terms, "
                    "or previous messages."
    )
    missing_information: list[str] = Field(
        default_factory=list,
        description="Information the manager would need to gather before acting."
    )
```

### Audit Log Schema

```python
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional


class AuditLogEntry(BaseModel):
    """
    One row in the RTB Compliance Audit Log. This is written to PostgreSQL
    after every triage decision. It is INSERT-ONLY — never updated or deleted.
    """
    id: UUID
    thread_id: UUID
    timestamp_utc: datetime
    message_summary: str
    sender_role: str
    intent: str
    urgency_level: str
    risk_tags: list[str]
    confidence_score: float = Field(ge=0.0, le=1.0)
    autonomy_threshold_at_decision: float = Field(ge=0.0, le=1.0)
    routing_decision: str = Field(
        description="Either 'AUTO_TRIAGED' or 'HUMAN_REVIEW_REQUIRED'"
    )
    recommended_action: str
    human_override: Optional[str] = None
    final_action_taken: Optional[str] = None
    manager_id: Optional[str] = None
```

### Knowledge Base Entry Schema

```python
class KnowledgeBaseEntry(BaseModel):
    """
    A single fact about a property. Stored in PostgreSQL and injected into
    the LLM prompt when processing messages for this property.
    """
    id: UUID
    property_id: UUID
    category: str = Field(
        description="Category of the entry. E.g., 'wifi', 'contacts', "
                    "'bin_collection', 'lease_terms', 'building_rules', 'nearby'."
    )
    question: str = Field(
        description="The question this entry answers. "
                    "E.g., 'What is the WiFi password?'"
    )
    answer: str = Field(
        description="The factual answer. E.g., 'riverside2024'"
    )
```

---

## 5. Desired Functionality — Full Feature Map

This section lists every feature from the business spec, organized by implementation
priority. Features marked **[DEMO]** are the ones you will show during the live demo.

### Tier 1 — Must Demo (Core Loop)

| # | Feature | What it does |
|---|---------|-------------|
| 1 | **Message Ingestion via HTTP** | Accept messages via a POST endpoint. No email/SMS integration needed — HTTP only for the PoC. **[DEMO]** |
| 2 | **Sender Resolution & Role Classification** | AI identifies who sent the message and classifies their role (tenant/landlord/contractor/etc.) with a confidence score. **[DEMO]** |
| 3 | **Intent, Topic & Structured Extraction** | AI extracts the intent (maintenance, payment, mundane question, etc.), a topic summary, and structured fields (dates, amounts, names). **[DEMO]** |
| 4 | **Urgency & Risk Scoring** | AI assigns Critical/High/Medium/Low urgency and risk tags (habitability, safety, legal, financial, reputational) with rationale. **[DEMO]** |
| 5 | **Recommended Next Actions** | AI suggests concrete next steps with an owner and time target. **[DEMO]** |
| 6 | **AI Autonomy Threshold** | Confidence-based auto-triage vs. hard-halt routing. Configurable slider. **[DEMO]** |
| 7 | **Property Knowledge Base** | Per-property facts injected into LLM context. **[DEMO]** |
| 8 | **Mundane Question Auto-Responder** | Auto-draft responses to FAQ-type tenant queries using the KB. **[DEMO]** |
| 9 | **RTB Compliance Audit Log** | Immutable record of every AI decision. **[DEMO]** |
| 10 | **Frontend Dashboard** | Case inbox, triage queue, thread view, AI reasoning panel, settings. **[DEMO]** |
| 11 | **AI Transparency** | Every AI response identifies itself as AI and explains its reasoning. **[DEMO]** |

### Tier 2 — Show If Time Permits

| # | Feature | What it does |
|---|---------|-------------|
| 12 | Thread & Context Linking | Group related messages into threads with session memory |
| 13 | Case Inbox | Group messages into issues/cases spanning multiple messages |
| 14 | Thread Timeline & Context View | Show prior messages, lease state, history in one timeline |
| 15 | Entity Pages | Dedicated views for tenant, property, unit, contractor entities |
| 16 | Confidence & Exception Review Queue | Low-confidence items surfaced for mandatory human review |
| 17 | Human-in-the-Loop Controls | Approve, edit, reject, override AI outputs |
| 18 | Missing-Information Detection | AI flags what info is needed before the manager can act |
| 19 | Contradiction Detection | AI flags conflicts with lease terms or previous messages |

### Tier 3 — Architecture Only (No Demo Required)

| # | Feature |
|---|---------|
| 20 | Queue & Prioritization Interface (sorting, filtering) |
| 21 | Handoff & Collaboration (assignment, status transitions) |
| 22 | Document Support (PDF/DOCX upload and Q&A) |
| 23 | SOPs, Templates & Playbooks |
| 24 | Portfolio Configuration (per-property rules) |
| 25 | Contractor Support (first-class entities) |
| 26 | Policy Compliance Checks |
| 27 | Developer Observability (LangFuse tracing) |

---

## 6. MVP Functional Requirements

These are the hard requirements for the PoC to be considered complete:

1. **Message-level:** Sender role, intent/topic, structured field extraction, urgency
   score, risk tags, and human-readable rationale — all via LangChain structured output.
2. **Knowledge-base-level:** Property-specific facts are stored and injected into every
   LLM call for that property.
3. **Auto-response-level:** Mundane questions are detected and answered automatically
   when confidence exceeds the autonomy threshold.
4. **Confidence-level:** Every triage result includes a numerical confidence score
   (0.0–1.0). The system routes to auto-triage or human review based on the threshold.
5. **Audit-level:** Every AI decision writes an immutable row to the RTB Compliance
   Audit Log with all fields populated.
6. **Transparency-level:** Every AI-generated response identifies itself as AI and
   explains its reasoning in natural language with evidence snippets.
7. **UI-level:** A polished React dashboard that shows the triage queue, thread view,
   AI reasoning, knowledge base management, autonomy slider, and audit log.

---

## 7. 90-Minute Build Plan

> **Strategy:** Build backend-first, prove it works via curl/Postman, then wire up the
> frontend. This way, even if the frontend is rough, you have a working AI pipeline
> you can demo from the terminal.

### Phase 1: Backend Foundation (0:00 — 0:25)

**Goal:** A running FastAPI server that accepts a message and returns a structured
AI triage result.

- [ ] **Minute 0–5:** Project scaffolding
  - Create directory structure: `backend/`, `frontend/`, `docker/`
  - Set up `backend/requirements.txt` with: `fastapi`, `uvicorn`, `langchain`,
    `langchain-openai` (or `langchain-anthropic`), `pydantic`, `python-dotenv`
  - Create `.env` with your API key (`OPENAI_API_KEY` or `ANTHROPIC_API_KEY`)
  - Create `backend/main.py` with a hello-world FastAPI app

- [ ] **Minute 5–15:** Pydantic schemas + LangChain chain
  - Copy the `TriageResult` schema from Section 4 into `backend/schemas.py`
  - Create `backend/chain.py`:
    - Build a `ChatPromptTemplate` with a system message explaining the property
      manager context and a `{message}` placeholder
    - Create the chain: `prompt | llm.with_structured_output(TriageResult)`
  - Test it: `python -c "from chain import ...; print(chain.invoke(...))"` with
    a sample tenant message

- [ ] **Minute 15–25:** FastAPI endpoints
  - `POST /api/messages/process` — accepts `{"message": "...", "property_id": "..."}`,
    runs the chain, returns the `TriageResult` as JSON
  - `GET /api/health` — returns `{"status": "ok"}`
  - Test via curl: `curl -X POST ... -d '{"message": "The boiler is broken"}'`
  - **Checkpoint:** You now have a working AI triage API. Everything from here is UI.

### Phase 2: Knowledge Base + Auto-Responder (0:25 — 0:40)

**Goal:** Property-specific facts are injected into the prompt, and mundane questions
get auto-responses.

- [ ] **Minute 25–32:** Knowledge Base
  - For the PoC, use an **in-memory dictionary** (not PostgreSQL) to store KB entries.
    You can migrate to PostgreSQL if time permits.
  - Create `backend/knowledge_base.py` with a dict like:
    ```python
    KNOWLEDGE_BASE = {
        "riverside_apartments": [
            {"question": "What is the WiFi password?", "answer": "riverside2024"},
            {"question": "When is bin collection?", "answer": "Tuesday and Friday"},
            ...
        ]
    }
    ```
  - Modify the LangChain prompt to inject KB entries for the relevant property:
    `"Property knowledge base:\n{kb_entries}"`
  - `POST /api/knowledge-base/{property_id}` — add a new KB entry
  - `GET /api/knowledge-base/{property_id}` — list all entries for a property

- [ ] **Minute 32–40:** Auto-Responder logic
  - After getting the `TriageResult`, check:
    ```python
    if result.is_mundane_question and result.overall_confidence >= threshold:
        return {"auto_response": result.auto_response_draft, "status": "auto_responded"}
    ```
  - Add `GET /api/config/autonomy-threshold` and `PUT /api/config/autonomy-threshold`
    endpoints (store the threshold as a global variable for now)
  - **Checkpoint:** curl a mundane question → get an auto-response. curl an urgent
    maintenance request → get a triage result with no auto-response. The AI Autonomy
    Threshold is functional.

### Phase 3: Audit Log (0:40 — 0:50)

**Goal:** Every AI decision is recorded immutably.

- [ ] **Minute 40–50:** Audit log
  - For the PoC, use an **in-memory list** (append-only) to store audit entries.
  - After every triage chain invocation, append an `AuditLogEntry` to the list.
  - `GET /api/audit-log` — returns all entries (most recent first)
  - `GET /api/audit-log/{thread_id}` — returns entries for a specific thread
  - **Checkpoint:** Process 3-4 messages via curl, then GET `/api/audit-log` and see
    every decision recorded with confidence scores and routing decisions.

### Phase 4: React Frontend (0:50 — 1:20)

**Goal:** A polished dashboard that makes the backend features visible.

- [ ] **Minute 50–60:** React scaffolding
  - `npm create vite@latest frontend -- --template react-ts`
  - Install dependencies: `npm install axios`
  - Create the layout: sidebar + main content area
  - Create a `MessageInput` component: textarea + submit button that POSTs to
    `/api/messages/process`

- [ ] **Minute 60–70:** Triage Result Display
  - Create a `TriageResultCard` component that renders:
    - Sender name and role (with a badge/pill for the role)
    - Urgency level (color-coded: red/orange/yellow/green)
    - Risk tags (as small badges)
    - Topic summary
    - Recommended actions (as a numbered list)
    - AI reasoning (expandable section)
    - Confidence score (as a progress bar or percentage)
    - Auto-response draft (if mundane question, shown in a highlighted box)

- [ ] **Minute 70–80:** Wow Factor UI Elements
  - **Autonomy Threshold Slider:** A range input (0.0–1.0) that calls
    `PUT /api/config/autonomy-threshold` on change
  - **Knowledge Base Panel:** A simple table showing KB entries for the selected
    property, with an "Add Entry" form
  - **Audit Log Table:** A table showing all audit entries with columns for
    timestamp, sender, intent, confidence, routing decision

- [ ] **Minute 80–85:** Polish
  - Add the Lette AI logo/name to the header
  - Ensure the auto-response has a visible AI disclosure tag
  - Color-code urgency levels in the triage queue
  - Add a "HUMAN REVIEW REQUIRED" red banner for low-confidence items

### Phase 5: Demo Prep (1:20 — 1:30)

- [ ] **Minute 85–90:** Prepare demo script
  - Pre-load 2-3 knowledge base entries for "Riverside Apartments"
  - Prepare 4 test messages to send during the demo:
    1. **Mundane question:** "Hey, what's the WiFi password for the building?"
       → Shows auto-response from KB
    2. **Urgent maintenance:** "There's water pouring through my ceiling from the
       unit above. It's been going on for 20 minutes."
       → Shows Critical urgency, habitability + safety risk tags, high confidence
    3. **Ambiguous message:** "Hi, I wanted to ask about something regarding my
       situation here" → Shows low confidence, HUMAN REVIEW REQUIRED
    4. **Rent issue:** "I won't be able to pay rent this month due to losing my job"
       → Shows financial risk tag, recommended actions including payment plan
  - Open the Audit Log after all 4 messages → show the complete trail
  - Drag the Autonomy Threshold slider → re-process message 3 with threshold at 0.5
    → watch it auto-triage this time

---

## 8. Design Principles

1. **Assist, don't replace:** Optimize for human decision velocity, not human elimination.
2. **Default to clarity:** Always show intent, context, action, confidence, and reasoning.
   Never merge these into an opaque summary.
3. **Be conservative under uncertainty:** Hard halt and escalate rather than auto-act on
   ambiguous signals.
4. **Keep actions concrete:** Recommendations must be operationally executable, not vague
   advice.
5. **Protect the operator:** Every AI-influenced decision is logged with enough fidelity
   to defend against legal challenge.
6. **Agent robustness:** The AI never refuses a tenant with "sorry, we don't have enough
   information." It answers best-effort, and if truly impossible, escalates directly to
   the manager — it does not leave the tenant hanging.
7. **AI transparency:** The agent always identifies itself as AI to end users and explains
   its reasoning, including which prior context or memory it relied on.

---

## 9. Success Metrics

| # | Metric | What to show in demo |
|---|--------|---------------------|
| 1 | Reduction in median triage time | Process a message in seconds vs. the minutes it takes manually |
| 2 | Reduction in time-to-first-action for critical items | Critical message → recommended action appears instantly |
| 3 | Correct-priority rate | Show that urgent = red, mundane = green, consistently |
| 4 | Agentic ROI rate | Show the % of messages auto-triaged vs. human-reviewed |
| 5 | RTB compliance coverage | Show that 100% of processed messages have audit log entries |
| 6 | Trust score | The AI reasoning panel lets managers verify *why* the AI decided what it did |

---

## 10. Out of Scope for PoC

These are explicitly **not** part of this build. Do not spend time on them:

1. Role-based access control (RBAC)
2. Multi-channel ingestion (email, SMS) — HTTP only
3. Production-grade security (HTTPS, auth) — HTTP only, no auth
4. PostgreSQL setup — use in-memory storage for the PoC
5. Docker / Docker Compose — run locally with `uvicorn` and `npm run dev`
6. Full entity pages (tenant, lease, contractor views)
7. Notification systems
8. Feedback capture loops
9. Global search
10. Reporting dashboards

---

> **Remember:** The goal is a *working demo*, not a production system. Every decision
> in this document optimizes for one thing: a compelling 5-minute live demonstration
> that shows the AI Autonomy Threshold, Property Knowledge Base, Mundane Question
> Auto-Responder, and RTB Compliance Audit Log working together end-to-end.
