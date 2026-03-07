# Lette AI: Desired Functionality

## Specification from business owner
### Purpose

Property managers deal with large volumes of communication from tenants, landlords, contractors, and prospects, often in messy, unstructured formats.

Your challenge is to build a system that helps process that communication intelligently by:

- identifying who messages are from
- understanding context across threads
- assessing urgency
- surfacing clear recommended actions

The goal is to help a property manager quickly understand what matters most and what they should do next

## Main specification
### Purpose
Lette AI helps property managers triage and act on high-volume inbound communication from tenants, landlords, contractors, and prospects.

The product should reduce time-to-understanding and time-to-action by turning messy, unstructured messages into clear priorities and recommended next steps.

### Problem Statement
Property managers receive communication across channels (email, SMS, portal notes, call transcripts) with inconsistent formats and fragmented context. This creates three operational failures:

1. Important issues are missed or handled too late.
2. Teams spend too much time figuring out context before acting.
3. Responses are inconsistent, causing poor tenant/owner experience.

#### Product Goals
1. Identify who each message is from and what relationship they have to a property.
2. Understand context across message threads and historical interactions.
3. Assess urgency and operational risk in a reliable, explainable way.
4. Surface recommended actions that make the next step obvious.
5. Answer mundane questions on the property manager's behalf, such as "What is the rent for this property?", "What is the WiFi password?", "Is there a Dunnes nearby?", and "How do I get in touch with the receptionist/security?"
6. Give property managers confidence in AI output through traceable reasoning and source links.
7. Ensure every end user understands they are interacting with AI and can see the reasoning and memory behind each answer.

### Non-Goals (Initial)
1. Fully autonomous outbound communication without human approval.
2. Solving full leasing/accounting workflows end-to-end.
3. A strongly secured application - we currently need to support a simple POC (Impl detail: HTTP communication only )
4. Production-grade admin and enterprise reliability features such as RBAC, notification systems, and advanced operational tooling.

### Primary User
- Property Manager (individual contributor or team lead) responsible for daily inbox triage, vendor coordination, and tenant/owner communication.

### Core User Jobs
1. "Tell me what needs attention right now."
2. "Tell me what this message means in context."
3. "Tell me what I should do next, and why."
4. "Help me hand this off clearly if someone else should own it."

### Entity Types (non-exhaustive)
This defines the main domain objects Lette AI should recognize and link when processing communication.

#### Sender / Actor entity types
1. Tenant
2. Landlord
3. Contractor
4. Prospect
5. Internal Staff
6. Legal / Regulator
7. Unknown (fallback until resolved)

#### Core business entities
1. Property (building/site)
2. Unit (apartment/house within a property)
3. Person (individual contact)
4. Organization (company/body, e.g., contractor company, ownership group, regulator)
5. Thread (conversation grouping across messages)
6. Message (single inbound/outbound communication item)
7. Attachment / Document (PDF, DOCX, image, etc.)
8. Lease / Tenancy (contractual relationship, terms, dates, obligations)
9. Issue / Case (normalized problem record, e.g., maintenance, payment dispute)
10. Action Recommendation (AI-proposed next step, owner, due target)
11. Urgency / Risk Assessment (priority level + risk tags + rationale)
12. Assignment (who owns follow-up)
13. Status (new, in-progress, waiting, resolved)

#### Optional / likely v1.5+ entities
1. Work Order (vendor dispatch and maintenance execution)
2. Payment / Arrears event
3. SLA Policy (portfolio-specific response targets)
4. Compliance Event (habitability, legal deadline, safety incident)

### Desired Functionality (What + Why)

<!--#### 1) Unified Message Ingestion
**What:** Ingest messages from multiple channels into a normalized timeline (email, SMS, portal notes, call transcript text).-->
Ingesting from multiple channels is a non-feature for now - operate via HTTP requests only first.

**Why:** Managers cannot triage effectively when context is split across systems.

#### 2) Sender Resolution and Role Classification
**What:** Identify likely sender entity (person/company), role (tenant/landlord/contractor/prospect/unknown), and confidence score; flag ambiguities for review.

**Why:** Correctly identifying who is speaking determines both urgency and the allowed/appropriate response path.

#### 3) Thread and Context Linking
**What:** Group related messages into threads and attach relevant historical context (prior complaints, open work orders, lease milestones, payment issues). Moreover, the system will have memory linked between every session; remembering context about every tenant, contractor, house, etc.

**Why:** Single messages are often incomplete; decisions require prior history.

#### 4) Case Inbox
**What:** Group messages into issues or cases so property managers work on problems, not isolated messages. A case may span multiple inbound and outbound messages, entities, and follow-up steps.

**Why:** Operational work is organized around resolving issues. A message-centric product hides the actual unit of work.

#### 5) Thread Timeline and Context View
**What:** Show prior messages, lease state, maintenance history, arrears, linked documents, and past actions in a single timeline or context view.

**Why:** Managers need one place to reconstruct what happened before deciding what to do next.

#### 6) Intent, Topic, and Structured Extraction
**What:** Extract structured signals from each message, such as maintenance request, rent/payment issue, legal/compliance concern, application/prospect question, scheduling, or general inquiry. The system should also extract concrete fields such as dates, unit numbers, contractor names, issue types, requested times, and monetary amounts.

**Why:** Structured intents enable routing, reporting, and reliable action recommendations.

#### 7) Urgency and Risk Scoring
**What:** Assign urgency level (Critical, High, Medium, Low) and risk tags (habitability, safety, legal, financial, reputational), with rationale tied to source text.

**Why:** Triage quality depends on prioritizing what is dangerous, costly, or time-sensitive first.

#### 8) Recommended Next Actions
**What:** Generate actionable recommendations per thread (e.g., dispatch vendor, request missing details, escalate to owner, respond with policy template), each with owner suggestion and due-time target.

**Why:** Managers need decision support, not just summaries.

#### 9) Frontend Dashboard
**What:** Provide a high-quality frontend dashboard for the property manager with a case inbox, triage queue, thread timeline, entity context, and model-generated reasoning visible in one place. The UI should feel polished, intentional, and production-caliber, not like an internal placeholder.

**Why:** This product will be judged through the interface. A strong UI is part of the product value, and the team explicitly has design capability that should show up in the result.

#### 10) Entity Pages
**What:** Provide dedicated pages or views for tenant, lease, property, unit, contractor, and landlord entities, each with a running history of communication, facts, documents, and linked cases.

**Why:** Property managers frequently navigate by entity rather than by inbox thread. Entity-centric views make investigation and follow-up faster.

#### 11) End-User AI Transparency
**What:** Every message presented to any user must explicitly state that the responder is AI. Under each message or email, the system should explain its decision in natural language, including which remembered facts or prior context it relied on.

**Why:** Transparency is a core product behavior, not a compliance afterthought. Users need to know they are talking to AI and why it answered the way it did.

#### 12) Explainability and Auditability
**What:** Show why the system made each classification/recommendation, including evidence snippets, confidence indicators, and memory references.

**Why:** Trust and accountability are mandatory in property operations, especially for legal/safety matters.

#### 13) Confidence and Exception Review
**What:** Provide a review queue for low-confidence classifications, ambiguous identity matches, and other exceptions that need human attention before the system can proceed confidently.

**Why:** A PoC should fail visibly under uncertainty, not silently produce incorrect assumptions in sensitive workflows.

#### 14) Human-in-the-Loop Controls
**What:** Allow property managers to approve, edit, reject, or override AI outputs before important outbound or high-risk actions are taken.

**Why:** Operational risk is reduced when human judgment remains in control, especially in a PoC where trust is still being established.

#### 15) Queue and Prioritization Interface
**What:** Provide a triage queue sorted by urgency, legal risk, aging, unanswered items, and SLA risk, with filters by property, sender role, topic, and status.

**Why:** The manager’s daily workflow starts with deciding what to address first.

#### 16) Handoff and Collaboration
**What:** Support assignment, notes, and status transitions (new, in-progress, waiting, resolved) for internal coordination.

**Why:** Communication handling is team-based; unassigned tasks lead to dropped issues.

#### 17) Support for adding documentation
**What:** Owners can add standard documents (PDFs, DOCX files, or Markdown documents) to entities. The system should be able to answer questions about these documents.

**Why:** Property operations depend on documents. Preloading those documents lets landlords reduce repetitive clarification work and gives the system grounded reference material.

#### 18) Standard Operating Procedures (SOPs), Templates, and Playbooks
**What:** The system should support explicit SOPs and response templates tied to issue types and events. For a given event X, the system should know the expected response pattern, operational steps, and constraints.

**Why:** Property operations are repetitive and policy-driven. Encoding SOPs makes AI behavior more reliable, easier to review, and closer to how real operators work.

#### 19) Portfolio Configuration
**What:** Support per-property or per-client rules for urgency thresholds, SLAs, escalation chains, and communication tone or policy.

**Why:** Different portfolios operate under different standards. The system needs configurable behavior to be useful across clients.

#### 20) Contractor support
**What:** The system should recognize contractors as first-class entities and retain contractor-specific context, history, and linked jobs. Automatic contractor outreach is future work.

**Why:** Contractor communication is operationally important even if automated dispatch is not part of the initial PoC.

#### 21) Missing-Information Detection
**What:** Detect when the current thread lacks information needed to act, and generate the follow-up question or clarification request that would unblock the workflow.

**Why:** Many operational delays come from incomplete requests rather than difficult decisions.

#### 22) Contradiction Detection
**What:** Flag when a new message conflicts with lease terms, previous promises, known facts, or earlier thread history.

**Why:** Property operations accumulate informal commitments. Contradiction detection reduces avoidable errors and bad follow-through.

#### 23) Policy Compliance Checks
**What:** Warn when a proposed response or recommendation may violate lease terms, SOPs, or operational policy.

**Why:** AI output must be constrained by the business rules the operator is accountable for.

#### 24) Configurations
The owner must be able to set the agency/autonomy of the model; essentially defining permissions and required human-in-the-loop interactions.

#### 25) Audit Trail
**What:** Record every recommendation, override, and outbound action in a traceable history linked to the relevant case, thread, and entities.

**Why:** Managers need a defensible record of what the system suggested, what humans changed, and what was ultimately sent or done.

#### 26) Developer Observability
**What:** The PoC should include developer-facing tracing and observability for agent runs, model calls, prompts, tool usage, and failures, using tooling such as LangFuse.

**Why:** Even if end-user reliability tooling is out of scope, the team still needs enough visibility to debug behavior, inspect traces, and improve the system during development.

#### 27) Security and isolation; confidentiality

What: tenant from one house wouldn't be able to query the data of a tenant from another house

Out of scope - a strongly secured application more than required (the app is currently a quality POC)

#### 28) Agent robustness

The agent must be robust - it won't refuse to the tenant "sorry, we don't have enough information". Try to answer best-effort, but if impossible, escalate directly to manager/owner.
Also, the agent would identify itself as AI to the end user.

### Functional Requirements (MVP)
1. Message-level: sender role, intent/topic, structured field extraction, urgency score, and rationale.
2. Case-level: messages are grouped into issues or cases with linked entities and status.
3. Thread-level: summary, linked context, memory references, contradiction detection, and next action suggestions.
4. Workflow-level: prioritized queue, SLA-aware triage, assignment, status tracking, and a polished dashboard UI.
5. Entity-level: tenant, lease, property, unit, contractor, and landlord pages expose history, facts, and documents.
6. User-facing transparency: every AI response identifies itself as AI and explains reasoning plus referenced memory in natural language.
7. SOP support: the system can apply templates and playbooks to common issue categories.
8. Safety and review: low-confidence outputs and ambiguous matches enter an exception review flow; policy compliance warnings are surfaced before risky actions.
9. Traceability: every recommendation links to evidence and every override or outbound action is captured in an audit trail.

### Success Metrics
1. Reduction in median triage time per message/thread.
2. Reduction in time-to-first-action for critical/high urgency items.
3. Increase in correct-priority rate (human-validated).
4. Reduction in missed SLA or overdue high-risk issues.
5. User-reported trust score for AI recommendations.

### Design Principles
1. Assist, don’t replace: optimize for human decision velocity.
2. Default to clarity: always show what, why, and confidence.
3. Be conservative under uncertainty: escalate rather than hallucinate.
4. Keep actions concrete: recommendations must be operationally executable.

### Future Work (Out of Scope for PoC)
1. Role-based access control (RBAC).
2. A richer action workspace for multi-step operations and dispatch management.
3. Global search across messages, entities, and documents.
4. Notification system for escalations, SLA breaches, and critical events.
5. Feedback capture loops for model improvement and annotation workflows.
6. Integration layer for PMS/CRM, email, SMS, ticketing, calendar, and vendor systems.
7. Reporting for volume, response time, SLA breaches, issue categories, and AI acceptance rate.
8. Evaluation console for replaying cases and benchmarking prompts or models.
9. Production-grade multi-tenant isolation.
10. Data retention, redaction, and other production-grade admin and reliability tooling beyond developer observability.

### Open Questions
1. Which channels are in scope for v1 ingestion?
2. What existing system(s) will be source-of-truth for tenant/property metadata?
3. What SLAs and urgency policies should be configurable per portfolio?
4. What legal/compliance review is required before production rollout?
