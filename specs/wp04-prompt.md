================================================================================
IMPLEMENT: WP04
================================================================================

Source: /home/maksym/Work/proj/lette_challenge/kitty-specs/001-lette-ai-inbox-triage-mvp/tasks/WP04-triage-workflow-and-observability.md

Workspace: /home/maksym/Work/proj/lette_challenge/.worktrees/001-lette-ai-inbox-triage-mvp-WP04

Constitution Context:
  - Constitution file not found at `.kittify/constitution/constitution.md`.
  - Run `spec-kitty constitution interview` then `spec-kitty constitution generate`.

╔==============================================================================╗
║  🚨 CRITICAL: WORK PACKAGE ISOLATION RULES                              ║
╠==============================================================================╣
║  YOU ARE ASSIGNED TO: WP04                                                    ║
║                                                                          ║
║  ✅ DO:                                                                  ║
║     • Only modify status of WP04                                            ║
║     • Only mark subtasks belonging to WP04                                 ║
║     • Ignore git commits and status changes from other agents           ║
║                                                                          ║
║  ❌ DO NOT:                                                              ║
║     • Change status of any WP other than WP04                               ║
║     • React to or investigate other WPs' status changes                 ║
║     • Mark subtasks that don't belong to WP04                              ║
║                                                                          ║
║  WHY: Multiple agents work in parallel. Each owns exactly ONE WP.       ║
║       Git commits from other WPs are other agents - ignore them.        ║
╚==============================================================================╝

<!-- WORKTREE_TOPOLOGY -->
{
  "feature": "001-lette-ai-inbox-triage-mvp",
  "target_branch": "main",
  "current_wp": "WP04",
  "your_base": null,
  "diff_command": "git diff main..HEAD",
  "stacked": true,
  "note": "Your branch is based on main. Other WPs in this feature use stacking.",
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
      "lane": "doing",
      "branch": "001-lette-ai-inbox-triage-mvp-WP04",
      "base": "main",
      "commits_ahead": 0
    },
    {
      "wp": "WP05",
      "lane": "planned",
      "branch": null,
      "base": "main",
      "dependencies": [
        "WP02",
        "WP03",
        "WP04"
      ]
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
     git commit -m "feat(WP04): <brief description>"
     git log -1 --oneline  # Verify commit succeeded
  2. Mark all subtasks as done:
     spec-kitty agent tasks mark-status T001 T002 T003 --status done
  3. Move WP to review:
     spec-kitty agent tasks move-task WP04 --to for_review --note "Ready for review"

✗ Blocked or cannot complete:
  spec-kitty agent tasks add-history WP04 --note "Blocked: <reason>"
================================================================================

📍 WORKING DIRECTORY:
   cd /home/maksym/Work/proj/lette_challenge/.worktrees/001-lette-ai-inbox-triage-mvp-WP04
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
work_package_id: WP04
title: Triage Workflow and Observability
lane: "doing"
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
agent: "GeminiCLI"
shell_pid: "79050"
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
      git commit -m "feat(WP04): <brief description>"
      git log -1 --oneline  # Verify commit succeeded
      (Use fix: for bugs, chore: for maintenance, docs: for documentation)
   2. Mark all subtasks as done:
      spec-kitty agent tasks mark-status T001 T002 T003 --status done
   3. Move WP to review (will check for uncommitted changes):
      spec-kitty agent tasks move-task WP04 --to for_review --note "Ready for review: <summary>"

⚠️  Blocked or cannot complete:
   spec-kitty agent tasks add-history WP04 --note "Blocked: <reason>"

⚠️  NOTE: The move-task command will FAIL if you have uncommitted changes!
     Commit all implementation files BEFORE moving to for_review.
     Dependent work packages need your committed changes.
================================================================================