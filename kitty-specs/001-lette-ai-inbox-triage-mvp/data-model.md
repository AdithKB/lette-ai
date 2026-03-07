# Data Model: Lette AI Application Foundation

## Modeling Rules

1. SQLAlchemy models define persistence.
2. Pydantic models define API and workflow transfer contracts.
3. Persistence models and transfer models are separate even when fields are similar.
4. Stable identifiers should be generated once and reused across API, workflow, and audit references.

## Core Entities

### Property

Fields:

1. `id`
2. `external_id`
3. `name`
4. `property_type`
5. `manager_name`
6. `unit_count`
7. `metadata_json`
8. `created_at`
9. `updated_at`

Relationships:

1. has many `units`
2. has many `leases`
3. has many `messages` indirectly through senders and units
4. has many `cases`

### Unit

Fields:

1. `id`
2. `property_id`
3. `unit_label`
4. `metadata_json`
5. `created_at`
6. `updated_at`

Relationships:

1. belongs to `property`
2. has many `leases`
3. may be referenced by `persons`

### Actor

This is the canonical entity for tenant, landlord, contractor, prospect, internal staff, legal/regulator, or unknown participants.

Fields:

1. `id`
2. `display_name`
3. `email`
4. `actor_type`
5. `organization_name`
6. `role_title`
7. `property_id`
8. `unit_id`
9. `confidence_score`
10. `ambiguity_flag`
11. `metadata_json`
12. `created_at`
13. `updated_at`

Relationships:

1. may belong to `property`
2. may belong to `unit`
3. has many `messages`
4. may participate in many `leases`
5. may be linked to many `cases`

### Lease

Fields:

1. `id`
2. `property_id`
3. `unit_id`
4. `status`
5. `start_date`
6. `end_date`
7. `terms_json`
8. `metadata_json`
9. `created_at`
10. `updated_at`

Relationships:

1. belongs to `property`
2. belongs to `unit`
3. linked to many `actors`
4. may be referenced by `threads`, `cases`, and `assessments`

### Message

Fields:

1. `id`
2. `external_id`
3. `thread_id`
4. `thread_position`
5. `sent_at`
6. `sender_actor_id`
7. `to_recipients_json`
8. `cc_recipients_json`
9. `subject`
10. `body`
11. `attachments_json`
12. `read`
13. `raw_payload_json`
14. `created_at`

Relationships:

1. belongs to `thread`
2. belongs to `sender actor`
3. may link to many `documents`
4. may support many `assessment_evidence` rows

### Thread

Fields:

1. `id`
2. `external_thread_id`
3. `current_status`
4. `summary_text`
5. `latest_message_at`
6. `urgency_level`
7. `risk_tags_json`
8. `unresolved_items_json`
9. `created_at`
10. `updated_at`

Relationships:

1. has many `messages`
2. may link to one primary `case`
3. has many `assessments`
4. has many `audit_events`

### Case

Fields:

1. `id`
2. `case_type`
3. `status`
4. `priority`
5. `owner_actor_id`
6. `primary_thread_id`
7. `property_id`
8. `summary_text`
9. `opened_at`
10. `closed_at`
11. `created_at`
12. `updated_at`

Relationships:

1. may own many `threads`
2. may link to many `actors`
3. has many `assessments`
4. has many `recommended_actions`
5. has many `overrides`
6. has many `audit_events`

### Document

Fields:

1. `id`
2. `entity_type`
3. `entity_id`
4. `source_message_id`
5. `file_name`
6. `mime_type`
7. `storage_path`
8. `extracted_text`
9. `ingestion_status`
10. `created_at`

Relationships:

1. belongs to an entity aggregate
2. may originate from a `message`

### Assessment

Fields:

1. `id`
2. `thread_id`
3. `case_id`
4. `workflow_run_id`
5. `sender_classification_json`
6. `structured_extraction_json`
7. `urgency_level`
8. `risk_tags_json`
9. `summary_text`
10. `rationale_text`
11. `policy_flags_json`
12. `created_at`

Relationships:

1. belongs to `thread`
2. may belong to `case`
3. has many `recommended_actions`
4. has many `assessment_evidence`
5. has many `overrides`

### AssessmentEvidence

Fields:

1. `id`
2. `assessment_id`
3. `message_id`
4. `evidence_kind`
5. `snippet_text`
6. `created_at`

Relationships:

1. belongs to `assessment`
2. belongs to `message`

### RecommendedAction

Fields:

1. `id`
2. `assessment_id`
3. `case_id`
4. `action_text`
5. `suggested_owner`
6. `target_response_window`
7. `status`
8. `created_at`
9. `updated_at`

Relationships:

1. belongs to `assessment`
2. may belong to `case`
3. has many `overrides`
4. has many `audit_events`

### Override

Fields:

1. `id`
2. `target_type`
3. `target_id`
4. `editor_identity`
5. `reason`
6. `override_payload_json`
7. `created_at`

Relationships:

1. applies to `assessment`, `recommended_action`, or `case`

### AuditEvent

Fields:

1. `id`
2. `aggregate_type`
3. `aggregate_id`
4. `event_type`
5. `actor_identity`
6. `payload_json`
7. `created_at`

Relationships:

1. belongs to a case/thread/action/assessment aggregate

## Enumerations

### ActorType

1. `tenant`
2. `landlord`
3. `contractor`
4. `prospect`
5. `internal`
6. `legal`
7. `unknown`

### UrgencyLevel

1. `critical`
2. `high`
3. `medium`
4. `low`

### CaseStatus

1. `new`
2. `in_progress`
3. `waiting`
4. `resolved`

### ActionStatus

1. `proposed`
2. `approved`
3. `rejected`
4. `completed`

## State Transitions

### Case

1. `new -> in_progress`
2. `in_progress -> waiting`
3. `waiting -> in_progress`
4. `in_progress -> resolved`
5. `waiting -> resolved`

### RecommendedAction

1. `proposed -> approved`
2. `proposed -> rejected`
3. `approved -> completed`

## Validation Rules

1. `Message.external_id` and `Thread.external_thread_id` must remain stable across re-imports.
2. `Assessment` cannot persist unless workflow output validates through Pydantic.
3. `Override.target_type` must reference an allowed aggregate type.
4. `UrgencyLevel` is restricted to `critical`, `high`, `medium`, `low`.
5. `ActorType` is restricted to the canonical enum list.
6. `AuditEvent` must include aggregate reference and event type.
