# Lette AI Spec Packages (Post-Foundation)

## Scope of this document
This is a product-spec packaging plan for work **after initial backend setup is complete**.

`In scope here`: what we are building and why, grouped for parallel implementation.
`Not in scope here`: technical stack/setup details already covered in the foundation spec.

## Goal
Enable multiple developers on different machines to implement in parallel with minimal conflicts by splitting work into product-owned packages.

## Priority Levels
1. `P0` Required for a usable MVP triage experience.
2. `P1` Required for a strong PoC and operational confidence.
3. `P2` Valuable extension after PoC.

## Parallel Grouping Strategy
Each group owns a distinct product surface so teams can work in parallel without stepping on each other:

1. `Group A`: Triage Intelligence (understanding and recommendations)
2. `Group B`: Manager Workflow Experience (queue, timelines, entity views)
3. `Group C`: Trust, Review, and Controls (transparency, review, policy)
4. `Group D`: Knowledge and Operations Memory (docs, SOPs, grounded answers)
5. `Group E`: Advanced Quality (deeper checks and optimization)

---

## Group A: Triage Intelligence
Owner surface: message/thread understanding and AI decision outputs.

### SP-A1 Sender and Role Resolution (`P0`)
**What**: Identify who a message is from and classify role (tenant, landlord, contractor, prospect, unknown) with confidence.

**Why**: Correct actor identification determines urgency, routing, and correct next action.

### SP-A2 Intent and Structured Extraction (`P0`)
**What**: Extract intent/topics and concrete structured fields (dates, unit, issue type, amounts, requested times, names).

**Why**: Structured understanding is required for reliable triage and downstream workflows.

### SP-A3 Urgency and Risk Assessment (`P0`)
**What**: Assign urgency level and risk tags with clear rationale.

**Why**: Managers must address dangerous/costly/time-sensitive items first.

### SP-A4 Recommended Next Actions (`P0`)
**What**: Propose actionable next steps with suggested owner and due target.

**Why**: Managers need decision support, not just summaries.

### SP-A5 Missing-Information Detection (`P1`)
**What**: Detect missing context and generate clarifying follow-up questions.

**Why**: Many delays are caused by incomplete requests.

### SP-A6 Agent Robustness and Escalation (`P1`)
**What**: Best-effort answering behavior with escalation to manager when an answer is not possible.

**Why**: Hard refusals reduce usefulness in daily operations.

---

## Group B: Manager Workflow Experience
Owner surface: day-to-day manager UI and triage workflow behavior.

### SP-B1 Case Inbox and Priority Queue (`P0`)
**What**: Case-based inbox and triage queue prioritizing urgent/high-risk work.

**Why**: Managers organize work by issues, not isolated messages.

### SP-B2 Thread Timeline and Context View (`P0`)
**What**: Unified thread context with relevant history, linked evidence, and prior actions.

**Why**: Decisions require context reconstruction in one place.

### SP-B3 Queue Filters and Sorting Rules (`P1`)
**What**: Sorting/filtering by urgency, legal risk, aging, unanswered items, SLA risk, property, role, topic, status.

**Why**: Teams need controllable triage views to manage real workloads.

### SP-B4 Handoff and Collaboration (`P1`)
**What**: Assignment, notes, and status transitions (`new`, `in-progress`, `waiting`, `resolved`).

**Why**: Work is team-based and requires explicit ownership.

### SP-B5 Entity-Centric Views (`P1`)
**What**: Dedicated pages for tenant, lease, property, unit, contractor, landlord with linked communication/cases/docs.

**Why**: Investigation often starts from an entity, not a thread.

### SP-B6 Dashboard Quality and Product Polish (`P1`)
**What**: Intentional, production-caliber dashboard UX for the triage workflow.

**Why**: Product value is judged through operational usability.

---

## Group C: Trust, Review, and Controls
Owner surface: explainability, human control, and policy-safe operation.

### SP-C1 End-User AI Transparency (`P0`)
**What**: Every AI response clearly states that it is AI and explains reasoning/context used.

**Why**: Transparency is required for trust and responsible use.

### SP-C2 Explainability and Evidence Visibility (`P0`)
**What**: Show evidence snippets, confidence indicators, and memory references behind classifications/recommendations.

**Why**: Operators need to verify and trust system decisions.

### SP-C3 Exception Review Queue (`P0`)
**What**: Dedicated review flow for low-confidence/ambiguous outputs.

**Why**: Uncertain cases should be surfaced visibly instead of silently accepted.

### SP-C4 Human-in-the-Loop Controls (`P0`)
**What**: Approve/edit/reject/override controls before consequential actions.

**Why**: Human judgment remains necessary in sensitive operations.

### SP-C5 Policy Compliance Warnings (`P1`)
**What**: Warn when proposed responses/actions may violate lease terms, SOPs, or policy.

**Why**: AI must operate inside business/accountability constraints.

### SP-C6 Portfolio and Autonomy Configuration (`P1`)
**What**: Per-portfolio settings for urgency/SLA/escalation/tone, plus configurable AI autonomy/approval level.

**Why**: Different portfolios require different operational rules.

### SP-C7 Audit Trail (`P0`)
**What**: Traceable history of recommendations, human overrides, and resulting outbound actions.

**Why**: Teams need defensible records of what was suggested and what was done.

---

## Group D: Knowledge and Operations Memory
Owner surface: document-grounded and policy-grounded operational intelligence.

### SP-D1 Documentation Attachment and Linking (`P1`)
**What**: Allow standard docs (PDF/DOCX/Markdown) to be attached to entities and accessible during triage.

**Why**: Operational answers depend on reference documents.

### SP-D2 Document-Grounded Q&A (`P1`)
**What**: Answer routine questions using linked documents and relevant historical memory.

**Why**: Reduces repetitive manager effort and improves answer consistency.

### SP-D3 SOPs, Templates, and Playbooks (`P1`)
**What**: Encode SOPs and response templates by issue type/event.

**Why**: Property ops are repetitive; playbooks improve consistency and reviewability.

### SP-D4 Contractor Context as First-Class (`P1`)
**What**: Treat contractors as first-class entities with persistent context/history and linked jobs.

**Why**: Contractor communication is core to operations even without full automation.

---

## Group E: Advanced Quality
Owner surface: higher-order correctness and long-term quality outcomes.

### SP-E1 Contradiction Detection (`P2`)
**What**: Flag conflicts between new messages and known facts, lease terms, or prior commitments.

**Why**: Prevents avoidable mistakes caused by inconsistent history.

### SP-E2 Success Metrics and Outcome Tracking (`P2`)
**What**: Track triage speed, time-to-first-action, prioritization accuracy, SLA misses, and trust score.

**Why**: Confirms whether the product is improving real operational outcomes.

---

## Parallel Implementation Plan (Conflict-Aware)

### Wave 1 (`P0`, parallel)
Run in parallel:
1. `Group A`: SP-A1 to SP-A4
2. `Group B`: SP-B1 and SP-B2
3. `Group C`: SP-C1, SP-C2, SP-C3, SP-C4, SP-C7

Conflict rule:
1. Group A owns AI output semantics.
2. Group B owns manager workflow surfaces.
3. Group C owns review/controls/transparency surfaces.

### Wave 2 (`P1`, parallel)
Run in parallel:
1. `Group A`: SP-A5, SP-A6
2. `Group B`: SP-B3 to SP-B6
3. `Group C`: SP-C5, SP-C6
4. `Group D`: SP-D1 to SP-D4

Conflict rule:
1. Group D owns knowledge-source behavior.
2. Group C owns policy and autonomy rules.
3. Group B owns presentation and workflow UX.

### Wave 3 (`P2`, parallel)
Run in parallel:
1. `Group E`: SP-E1, SP-E2

---

## Package Summary by Priority

### `P0`
1. SP-A1, SP-A2, SP-A3, SP-A4
2. SP-B1, SP-B2
3. SP-C1, SP-C2, SP-C3, SP-C4, SP-C7

### `P1`
1. SP-A5, SP-A6
2. SP-B3, SP-B4, SP-B5, SP-B6
3. SP-C5, SP-C6
4. SP-D1, SP-D2, SP-D3, SP-D4

### `P2`
1. SP-E1, SP-E2
