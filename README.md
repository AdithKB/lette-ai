# Lette AI — Intelligent Property Management Triage

> **One inbox. Thousands of messages. Zero dropped balls.**

**Origin:** Built as an MVP at the Give(a)Go Dublin hackathon (Mar 2026) with a small team. I continued developing it solo afterward — CQRS read models, LangGraph human-in-the-loop review, Row-Level Security multi-tenancy, two-tier cost-aware model routing, and the production-scaling design work all came after the hackathon.

Lette AI is an autonomous triage engine for property managers. It reads every inbound message — from tenants, contractors, regulators, and prospects — classifies urgency, identifies risks, and either handles it automatically or escalates to a human. Think of it as a senior property manager that never sleeps, never forgets, and explains every decision it makes.

---

## The Problem

A mid-size Irish property management firm handles **200+ messages per day** across 5+ buildings. Maintenance emergencies get buried under WiFi password requests. RTB legal notices sit unread next to lease renewal questions. The cost? Missed deadlines, regulatory fines, and tenant churn.

## The Solution

Lette AI triages every message in real-time:

| What comes in | What Lette does |
|---|---|
| "Water leaking through my ceiling light" | **CRITICAL** — dispatches emergency plumber, flags electrical hazard, notifies insurance |
| "What's the WiFi password?" | **AUTO-RESPOND** — pulls answer from property knowledge base, sends reply instantly |
| "RTB Dispute Notification DR-2026-0847" | **CRITICAL + LEGAL** — flags 28-day deadline, compiles records, alerts legal counsel |
| "My direct debit failed" | **MEDIUM** — sends new mandate form, notes no arrears flag needed |

Every decision includes full **AI reasoning**, **evidence snippets**, **risk tags**, and an **audit trail** — so managers can trust it, regulators can inspect it, and tenants get faster responses.

---

## How It Works

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Inbound     │────>│  LangChain       │────>│  Triage Result  │
│  Message     │     │  Triage Chain    │     │  (23 fields)    │
│              │     │                  │     │                 │
│  + property  │     │  System prompt   │     │  - urgency      │
│    context   │     │  + KB injection  │     │  - risk tags    │
│              │     │  + structured    │     │  - actions      │
│              │     │    output        │     │  - auto-reply   │
└─────────────┘     └──────────────────┘     │  - reasoning    │
                                              │  - audit log    │
                                              └─────────────────┘
```

**Architecture:**

- **Frontend** — React + Vite + Tailwind. Triage queue, detail panel with AI reasoning, audit log dashboard, adjustable autonomy threshold slider.
- **Backend** — FastAPI + LangChain. Structured LLM output (Gemini/Claude/GPT-4o), property knowledge base, in-memory audit log.
- **AI Core** — `llm.with_structured_output(TriageResult)` forces the LLM to return a validated 23-field Pydantic model. No regex parsing, no prayer-based JSON extraction.

**Key Design Decisions:**

- **Autonomy Threshold** (default: 0.85) — Messages above this confidence score are auto-triaged. Below it, they're flagged for human review. Adjustable in real-time via the UI slider or API.
- **Knowledge Base Injection** — Property-specific facts (WiFi passwords, emergency contacts, bin schedules, lease terms) are injected into the LLM prompt so mundane questions get instant, accurate answers.
- **Full Explainability** — Every triage result includes `reasoning`, `urgency_rationale`, `evidence_snippets`, `contradictions_detected`, and `missing_information`. The AI shows its work.

---

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+
- An LLM API key (one of: Google Gemini, Anthropic Claude, or OpenAI)

### 1. Clone and install

```bash
git clone <repo-url>
cd lette-challenge

# Backend
pip install -e .

# Frontend
cd frontend && npm install && cd ..
```

### 2. Configure your API key

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your-gemini-key-here
```

Or use Anthropic/OpenAI instead:
```env
ANTHROPIC_API_KEY=sk-ant-...
# or
OPENAI_API_KEY=sk-...
```

Only one key is needed. The system auto-detects which provider to use.

### 3. Start the backend

```bash
uvicorn backend.app.main:app --port 8000
```

The API is now live at `http://localhost:8000`. Swagger docs at `http://localhost:8000/docs`.

### 4. Start the frontend

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/messages/process` | Triage a message — returns full AI analysis |
| `GET` | `/api/audit-log` | View all triage decisions with confidence & routing |
| `GET` | `/api/config/autonomy-threshold` | Get current autonomy threshold |
| `PUT` | `/api/config/autonomy-threshold` | Update threshold in real-time |
| `GET` | `/health` | Health check |

### Example: Triage a message

```bash
curl -X POST http://localhost:8000/api/messages/process \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the wifi?", "property_id": "prop_001"}'
```

**Response** (trimmed):
```json
{
  "intent": "mundane_question",
  "urgency": "low",
  "is_mundane_question": true,
  "overall_confidence": 0.95,
  "auto_response_draft": "The WiFi network is 'CityNorth-Residents' and the password is 'citynorth2024'.",
  "reasoning": "Straightforward factual question answerable from the property knowledge base."
}
```

---

## Properties in the Knowledge Base

| ID | Property | KB Entries |
|----|----------|------------|
| `prop_001` | Citynorth Quarter | WiFi, emergency contacts, bin collection, parking, quiet hours, lease terms |
| `prop_002` | Reds Works | WiFi, plumber, RPZ status, pet policy, parking |
| `prop_003` | Graylings | WiFi, electrician, bin collection, quiet hours, gym |
| `prop_004` | Ilah Residences | WiFi, building manager, deposit terms, lease terms, Luas stop |
| `prop_005` | Thornbury Village | WiFi, property manager, rent payment methods, bin collection, parking |

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | React 18, Vite, Tailwind CSS, Lucide icons |
| Backend | FastAPI, Pydantic v2, LangChain |
| AI | Gemini 2.5 Flash / Claude Sonnet / GPT-4o (auto-detected) |
| Schema Sync | Shared type definitions between `frontend/src/types.ts` and `backend/app/schemas/workflow/triage.py` |

---

## What Makes This Different

1. **Structured AI output** — Not "here's some JSON, good luck parsing it." The LLM is forced to produce a validated Pydantic model via tool-calling. Every field is typed, every enum is constrained.

2. **Explainable decisions** — Every triage result includes the AI's reasoning chain, evidence snippets from the original message, detected contradictions, and identified gaps. This isn't a black box.

3. **Adjustable autonomy** — The threshold slider lets managers dial AI independence up or down in real-time. New to the system? Set it to 0.99 and review everything. Trust it? Drop to 0.70 and let it fly.

4. **Irish property context** — Built with RTB regulations, RPZ rent caps, and Irish property management workflows baked into the prompt. This isn't a generic chatbot with a property management skin.

5. **Audit trail** — Every decision is logged with the confidence score, threshold at time of decision, and routing outcome. Built for compliance from day one.

---

*Built for the Lette AI Challenge.*
