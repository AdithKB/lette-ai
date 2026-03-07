---
work_package_id: WP04
title: Triage Workflow and Observability
lane: "done"
dependencies:
- WP02
base_branch: main
base_commit: 0b9f00bd9a0e1022074af5c173496c86477416e7
created_at: '2026-03-07T15:56:17.710289+00:00'
subtasks:
- T016
- T017
- T018
- T019
- T020
- T021
phase: Phase 3 - AI Workflow and Observability Layer
assignee: ''
agent: GeminiCLI
shell_pid: '79050'
review_status: "approved"
reviewed_by: "MRiabov"
review_feedback: ''
history:
- timestamp: '2026-03-07T15:12:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-009
- FR-010
- FR-011
- FR-015
- NFR-005
- NFR-006
- C-002
- C-005
---

# Work Package Prompt: WP04 – Triage Workflow and Observability

## Objectives & Success Criteria

- Implement the first real LangGraph triage path over stored thread data.
- Enforce typed workflow I/O with Pydantic.
- Persist assessment outputs, recommendations, and evidence links.
- Capture LangFuse traces for all workflow runs.

## Context & Constraints

- Source docs:
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/plan.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/data-model.md`
  - `/home/maksym/Work/proj/lette_challenge/specs/desired-architecture.md`
- Use LangChain for model/tool abstractions and LangGraph for orchestration.
- AI outputs must fail closed when they do not validate.
- This workflow is foundational; it should not bake API-layer concerns into graph nodes.

## Implementation Command

```bash
source /home/maksym/Work/proj/lette_challenge/.venv/bin/activate && spec-kitty implement WP04 --base WP02
```

## Subtasks & Detailed Guidance

### Subtask T016 – Build model provider configuration and LangChain adapters
- **Purpose**: Create a stable entrypoint for model access and prompt/tool configuration.
- **Steps**:
  - Add provider config wiring under `backend/app/core/`.
  - Implement model adapter setup under the workflow layer.
- **Files**:
  - `backend/app/core/config.py`
  - `backend/app/workflows/triage/modeling.py` or equivalent
- **Parallel?**: No.

### Subtask T017 – Define LangGraph state and typed workflow schemas
- **Purpose**: Prevent workflow state from drifting into untyped dictionaries.
- **Steps**:
  - Define workflow input, state, and output models in `backend/app/schemas/workflow/`.
  - Ensure the graph nodes consume and emit typed objects.
- **Files**:
  - `backend/app/schemas/workflow/*.py`
  - `backend/app/workflows/triage/state.py`
- **Parallel?**: No.

### Subtask T018 – Implement triage graph nodes
- **Purpose**: Build the actual triage logic path for context loading, extraction, urgency, and recommendations.
- **Steps**:
  - Add nodes for loading thread context and relevant evidence.
  - Add nodes for extraction/classification/assessment generation.
  - Add graph assembly and invocation entrypoints.
- **Files**:
  - `backend/app/workflows/triage/*.py`
- **Parallel?**: No.

### Subtask T019 – Persist workflow outputs and evidence
- **Purpose**: Convert workflow results into durable application state.
- **Steps**:
  - Persist assessments, recommendations, evidence links, and workflow run IDs.
  - Ensure repeated triage runs do not create incoherent partial state.
- **Files**:
  - `backend/app/domain/services/*.py`
  - `backend/app/db/repositories/*.py`
- **Parallel?**: No.

### Subtask T020 – Instrument LangFuse traces
- **Purpose**: Make AI runs observable during development.
- **Steps**:
  - Add LangFuse initialization and per-run trace capture.
  - Attach workflow metadata, status, and identifiers useful for debugging.
- **Files**:
  - `backend/app/core/observability.py`
  - `backend/app/workflows/triage/*.py`
- **Parallel?**: Yes.

### Subtask T021 – Add fail-closed workflow validation
- **Purpose**: Enforce strict typed outputs and prevent silent degradation.
- **Steps**:
  - Reject or surface invalid model outputs explicitly.
  - Persist failure-safe states where useful, but do not smuggle invalid data past the workflow boundary.
- **Files**:
  - `backend/app/workflows/triage/*.py`
  - `backend/app/domain/services/*.py`
- **Parallel?**: No.

## Test Strategy

- Add coverage for:
  - valid workflow execution
  - invalid output rejection
  - persisted assessment/result creation
  - trace ID or observable LangFuse instrumentation path

## Risks & Mitigations

- **Risk**: Prompt-only logic leaks into untracked code paths.
  - **Mitigation**: Keep all triage entrypoints inside LangGraph services.
- **Risk**: Observability becomes partial or inconsistent.
  - **Mitigation**: Treat trace creation as part of the workflow contract.

## Review Guidance

- Confirm workflow models are typed and not dict-shaped.
- Confirm traces are emitted for success and failure paths.
- Confirm persistence is evidence-linked and not merely summary text storage.

## Activity Log

- 2026-03-07T15:12:36Z – system – lane=planned – Prompt created.
- 2026-03-07T15:56:17Z – GeminiCLI – shell_pid=79050 – lane=doing – Assigned agent via workflow command
- 2026-03-07T16:00:26Z – GeminiCLI – shell_pid=79050 – lane=for_review – Ready for review: Implemented triage workflow with LangGraph, LangFuse, and full persistence.
- 2026-03-07T16:02:19Z – GeminiCLI – shell_pid=79050 – lane=done – Review passed: Mark all for_review features as done per user instruction. | Done override: User explicitly instructed to mark all for_review features as done without full review/merge check.
