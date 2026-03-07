================================================================================
IMPLEMENT: WP05
================================================================================

Source: /home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/tasks/WP05-http-api-surface-and-review-flows.md

Workspace: /home/maksym/Work/proj/lette_challenge/.worktrees/001-lette-ai-inbox-triage-mvp-WP05

Constitution Context:
  - Constitution file not found at `.kittify/constitution/constitution.md`.
  - Run `spec-kitty constitution interview` then `spec-kitty constitution generate`.

╔==============================================================================╗
║  🚨 CRITICAL: WORK PACKAGE ISOLATION RULES                              ║
╠==============================================================================╣
║  YOU ARE ASSIGNED TO: WP05                                                    ║
║                                                                          ║
║  ✅ DO:                                                                  ║
║     • Only modify status of WP05                                            ║
║     • Only mark subtasks belonging to WP05                                 ║
║     • Ignore git commits and status changes from other agents           ║
║                                                                          ║
║  ❌ DO NOT:                                                              ║
║     • Change status of any WP other than WP05                               ║
║     • React to or investigate other WPs' status changes                 ║
║     • Mark subtasks that don't belong to WP05                              ║
║                                                                          ║
║  WHY: Multiple agents work in parallel. Each owns exactly ONE WP.       ║
║       Git commits from other WPs are other agents - ignore them.        ║
╚==============================================================================╝

<!-- WORKTREE_TOPOLOGY -->
{
  "feature": "001-lette-ai-inbox-triage-mvp",
  "target_branch": "main",
  "current_wp": "WP05",
  "your_base": {
    "branch": "001-lette-ai-inbox-triage-mvp-WP04",
    "wp": "WP04"
  },
  "diff_command": "git diff 001-lette-ai-inbox-triage-mvp-WP04..HEAD",
  "stacked": true,
  "note": "Your branch stacks on WP04, NOT main. Do not worry about being 'behind main'.",
  "entries": [
    {
      "wp": "WP01",
      "lane": "done",
      "branch": "001-lette-ai-inbox-triage-mvp-WP01",
      "base": "main"
    },
    {
      "wp": "WP02",
      "lane": "done",
      "branch": "001-lette-ai-inbox-triage-mvp-WP02",
      "base": "main",
      "commits_ahead": 0
    },
    {
      "wp": "WP03",
      "lane": "done",
      "branch": "001-lette-ai-inbox-triage-mvp-WP03",
      "base": "WP02",
      "dependencies": [
        "WP02"
      ]
    },
    {
      "wp": "WP04",
      "lane": "for_review",
      "branch": "001-lette-ai-inbox-triage-mvp-WP04",
      "base": "main",
      "commits_ahead": 1
    },
    {
      "wp": "WP05",
      "lane": "doing",
      "branch": "001-lette-ai-inbox-triage-mvp-WP05",
      "base": "WP04",
      "commits_ahead": 0
    },
    {
      "wp": "WP06",
      "lane": "planned",
      "branch": null,
      "base": "main",
      "dependencies": [
        "WP01",
        "WP02",
        "WP03",
        "WP04",
        "WP05"
      ]
    }
  ]
}
<!-- /WORKTREE_TOPOLOGY -->

================================================================================
WHEN YOU'RE DONE:
================================================================================
✓ Implementation complete and tested:
  1. **Commit your implementation files:**
     git status  # Check what you changed
     git add <your-implementation-files>  # NOT WP status files
     git commit -m "feat(WP05): <brief description>"
     git log -1 --oneline  # Verify commit succeeded
  2. Mark all subtasks as done:
     spec-kitty agent tasks mark-status T001 T002 T003 --status done
  3. Move WP to review:
     spec-kitty agent tasks move-task WP05 --to for_review --note "Ready for review"

✗ Blocked or cannot complete:
  spec-kitty agent tasks add-history WP05 --note "Blocked: <reason>"
================================================================================

📍 WORKING DIRECTORY:
   cd /home/maksym/Work/proj/lette_challenge/.worktrees/001-lette-ai-inbox-triage-mvp-WP05
   # All implementation work happens in this workspace
   # When done, return to repo root: cd /home/maksym/Work/proj/lette_challenge

📋 STATUS TRACKING:
   kitty-specs/ is excluded via sparse-checkout (status tracked in main)
   Status changes auto-commit to main branch (visible to all agents)
   ⚠️  You will see commits from other agents - IGNORE THEM
================================================================================

╔==============================================================================╗
║  WORK PACKAGE PROMPT BEGINS                                            ║
╚==============================================================================╝

---
work_package_id: WP05
title: HTTP API Surface and Review Flows
lane: "doing"
dependencies:
- WP02
- WP03
- WP04
base_branch: 001-lette-ai-inbox-triage-mvp-WP04
base_commit: e3c073350d257d317997f091c761dd0938b41664
created_at: '2026-03-07T16:00:53.292900+00:00'
subtasks:
- T022
- T023
- T024
- T025
- T026
- T027
phase: Phase 4 - API Contract and Review Flows
assignee: ''
agent: "GeminiCLI"
shell_pid: "82530"
review_status: ''
reviewed_by: ''
review_feedback: ''
history:
- timestamp: '2026-03-07T15:12:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-006
- FR-007
- FR-008
- FR-012
- FR-015
- NFR-004
- C-004
- C-005
---

# Work Package Prompt: WP05 – HTTP API Surface and Review Flows

## Objectives & Success Criteria

- Expose the first stable frontend-consumable HTTP API for the foundation.
- Support ingestion, queue, detail, triage trigger, status update, override, and audit retrieval flows.
- Align the implemented API with the foundation OpenAPI contract.

## Context & Constraints

- Source docs:
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/contracts/openapi-foundation.yaml`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/plan.md`
  - `/home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/data-model.md`
- Route handlers should remain thin.
- API payloads must be typed Pydantic models, not ORM serialization by accident.
- The queue and detail endpoints are the frontend unblockers for this milestone.

## Implementation Command

```bash
source /home/maksym/Work/proj/lette_challenge/.venv/bin/activate && spec-kitty implement WP05 --base WP04
```

## Subtasks & Detailed Guidance

### Subtask T022 – Implement service and ingestion trigger routes
- **Purpose**: Expose the operational entrypoints needed for the composed application.
- **Steps**:
  - Implement health/readiness route registration if not already fully wired.
  - Add dataset ingestion trigger route and triage trigger route.
- **Files**:
  - `backend/app/api/routes/system.py`
  - `backend/app/api/routes/ingest.py`
  - `backend/app/api/routes/triage.py`
- **Parallel?**: No.

### Subtask T023 – Implement queue listing endpoint
- **Purpose**: Provide the primary dashboard list surface.
- **Steps**:
  - Implement queue repository/service queries.
  - Return typed queue summary payloads aligned with the contract.
- **Files**:
  - `backend/app/api/routes/queue.py`
  - `backend/app/schemas/api/queue.py`
  - relevant service/repository modules
- **Parallel?**: No.

### Subtask T024 – Implement case/thread/entity/document detail endpoints
- **Purpose**: Expose the detail surfaces frontend work will rely on immediately.
- **Steps**:
  - Implement case detail endpoint.
  - Implement thread detail endpoint with messages, assessments, and recommendations.
  - Implement entity detail and document detail endpoints.
- **Files**:
  - `backend/app/api/routes/cases.py`
  - `backend/app/api/routes/threads.py`
  - `backend/app/api/routes/entities.py`
  - `backend/app/api/routes/documents.py`
- **Parallel?**: No.

### Subtask T025 – Implement status, override, and audit endpoints
- **Purpose**: Support review workflows and traceable human intervention.
- **Steps**:
  - Implement case status update route.
  - Implement override creation route.
  - Implement audit-history retrieval shape where needed.
- **Files**:
  - `backend/app/api/routes/cases.py`
  - `backend/app/api/routes/overrides.py`
  - supporting services/repositories
- **Parallel?**: No.

### Subtask T026 – Wire dependencies and consistent error handling
- **Purpose**: Keep the API layer composable and predictable.
- **Steps**:
  - Centralize service construction and request-scoped dependencies.
  - Standardize validation and domain error translation.
- **Files**:
  - `backend/app/api/dependencies.py`
  - `backend/app/api/errors.py` or equivalent
- **Parallel?**: Yes.

### Subtask T027 – Align emitted OpenAPI contract output
- **Purpose**: Prevent API drift from breaking frontend work.
- **Steps**:
  - Compare implemented routes and schemas to `openapi-foundation.yaml`.
  - Update one or the other deliberately where mismatches exist.
  - Ensure the generated OpenAPI output stays frontend-usable.
- **Files**:
  - `backend/app/main.py`
  - `kitty-specs/001-lette-ai-inbox-triage-mvp/contracts/openapi-foundation.yaml` if required
- **Parallel?**: Yes.

## Test Strategy

- Verify:
  - queue returns typed summary objects
  - detail routes return linked context
  - status and override writes persist correctly
  - triage trigger is reachable and returns a typed execution response

## Risks & Mitigations

- **Risk**: Handlers leak storage shape to clients.
  - **Mitigation**: Return explicit response models only.
- **Risk**: OpenAPI contract drifts from implementation.
  - **Mitigation**: Treat contract alignment as a dedicated subtask, not an afterthought.

## Review Guidance

- Confirm routes map cleanly to the contract file.
- Confirm error handling is consistent across route modules.
- Confirm queue payloads are summary-oriented and detail payloads are richer but still typed.

## Activity Log

- 2026-03-07T15:12:36Z – system – lane=planned – Prompt created.
- 2026-03-07T16:00:53Z – GeminiCLI – shell_pid=82530 – lane=doing – Assigned agent via workflow command


╔==============================================================================╗
║  WORK PACKAGE PROMPT ENDS                                              ║
╚==============================================================================╝

================================================================================
🎯 IMPLEMENTATION COMPLETE? RUN THESE COMMANDS:
================================================================================

✅ Implementation complete and tested:
   1. **Commit your implementation files:**
      git status  # Check what you changed
      git add <your-implementation-files>  # NOT WP status files
      git commit -m "feat(WP05): <brief description>"
      git log -1 --oneline  # Verify commit succeeded
      (Use fix: for bugs, chore: for maintenance, docs: for documentation)
   2. Mark all subtasks as done:
      spec-kitty agent tasks mark-status T001 T002 T003 --status done
   3. Move WP to review (will check for uncommitted changes):
      spec-kitty agent tasks move-task WP05 --to for_review --note "Ready for review: <summary>"

⚠️  Blocked or cannot complete:
   spec-kitty agent tasks add-history WP05 --note "Blocked: <reason>"

⚠️  NOTE: The move-task command will FAIL if you have uncommitted changes!
     Commit all implementation files BEFORE moving to for_review.
     Dependent work packages need your committed changes.
================================================================================