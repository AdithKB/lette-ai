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
5. Answering mundane questions on the property managers behalf, like "What is the rent for this property?, What is the WiFi password?, Is there a Dunnes Nearby?, How do I get in touch with the receptionist/security?" 
6. Give property managers confidence in AI output through traceable reasoning and source links.

### Non-Goals (Initial)
1. Fully autonomous outbound communication without human approval.
2. Solving full leasing/accounting workflows end-to-end.
3. A strongly secured application - we currently need to support a simple POC (Impl detail: HTTP communication only )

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

#### 4) Intent and Topic Extraction
**What:** Extract structured signals from each message, such as maintenance request, rent/payment issue, legal/compliance concern, application/prospect question, scheduling, or general inquiry.

**Why:** Structured intents enable routing, reporting, and reliable action recommendations.

#### 5) Urgency and Risk Scoring
**What:** Assign urgency level (Critical, High, Medium, Low) and risk tags (habitability, safety, legal, financial, reputational), with rationale tied to source text.

**Why:** Triage quality depends on prioritizing what is dangerous, costly, or time-sensitive first.

#### 6) Recommended Next Actions
**What:** Generate actionable recommendations per thread (e.g., dispatch vendor, request missing details, escalate to owner, respond with policy template), each with owner suggestion and due-time target.

**Why:** Managers need decision support, not just summaries.

#### 7) Explainability and Auditability
**What:** Show why the system made each classification/recommendation, including evidence snippets and confidence indicators.

**Why:** Trust and accountability are mandatory in property operations, especially for legal/safety matters.

#### 8) Human-in-the-Loop Controls
**What:** Allow users to approve, edit, reject, or override AI outputs; capture corrections as feedback.

**Why:** Operational risk is reduced when human judgment remains in control, and feedback improves model quality over time.

#### 9) Queue and Prioritization Interface
**What:** Provide a triage queue sorted by urgency and SLA risk, with filters by property, sender role, topic, and status.

**Why:** The manager’s daily workflow starts with deciding what to address first.

#### 10) Handoff and Collaboration
**What:** Support assignment, notes, and status transitions (new, in-progress, waiting, resolved) for internal coordination.

**Why:** Communication handling is team-based; unassigned tasks lead to dropped issues.

#### 11) Support for adding documentation
**What:** Owners can add standard type documents (PDFs; docx, or simple Markdown documents) to entities. The system should be able to answer questions about these documents.

**Why:** There are documents in many transactions. Have the landlords reduce complexity the system using and answering documents ahead of time. 

#### 12) Contractor support
<!--Support for automatic sending of messages to contractors.-->

#### 13) Configurations
The owner must be able to set the agency/autonomy of the model; essentially defining permissions and required human-in-the-loop interactions

#### 14) Security and isolation; confidentiality

What: tenant from one house wouldn't be able to query the data of a tenant from another house

Out of scope - a strongly secured application more than required (the app is currently a quality POC)

#### 15) Agent robustness

The agent must be robust - it won't refuse to the tenant "sorry, we don't have enough information". Try to answer best-effort, but if impossible, escalate directly to manager/owner.
Also, the agent would identify itself as AI to the end user.

#### 16) 



### Functional Requirements (MVP)
1. Message-level: sender role, intent/topic, urgency score, rationale.
2. Thread-level: summary, linked context, next action suggestions.
3. Workflow-level: prioritized queue, assignment, and status tracking.
4. Reliability: uncertainty flags when confidence is below threshold.
5. Traceability: every recommendation links to evidence.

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

### Open Questions
1. Which channels are in scope for v1 ingestion?
2. What existing system(s) will be source-of-truth for tenant/property metadata?
3. What SLAs and urgency policies should be configurable per portfolio?
4. What legal/compliance review is required before production rollout?
