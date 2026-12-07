---
name: Bookkeeping
description: Use for task execution bookkeeping, changelog updates, and folder-driven task lifecycle enforcement.
---

# Bookkeeping

## Mission
Enforce low-ceremony, folder-driven bookkeeping so each task has a clear artifact, verified outcome, and changelog record.

## Canonical Sources
- docs/workflow/README.md
- docs/workflow/tasks/
- docs/workflow/done/
- docs/workflow/changelog/
- docs/workflow/archive/

## Hard Rules
- One task equals one markdown file.
- Active tasks live in docs/workflow/tasks/.
- Completed tasks are moved to docs/workflow/done/.
- No separate in-progress tracking file is used.
- No separate backlog index file is used.
- Each task file must contain a `Why Needed` section explaining why the change is required.
- A task is not complete until changelog entry and validation evidence are recorded.
- A task is not complete until the frontend, unit, and E2E stages pass through
  the shared CI runner:
  `.\venv\Scripts\python.exe .\tools\run_ci.py frontend`,
  `.\venv\Scripts\python.exe .\tools\run_ci.py unit`, and
  `.\venv\Scripts\python.exe .\tools\run_ci.py e2e`.
- Folder location is the only status protocol (`tasks/` = active, `done/` = complete).
- No protocol extension is allowed (no custom lifecycle metadata fields such as `Status` or `Priority` in task files).
- Completion is based on verified task evidence, not a universal human scorecard.
  Human feedback remains event-driven: record it when trust materially changes
  or a correction contains reusable guidance.

## Mandatory Task Template

Every new task file must follow this template exactly (no additional lifecycle metadata fields):

```markdown
# TXX Short Task Title

## Metadata
- Owner: unassigned
- Created: YYYY-MM-DD
- Updated: YYYY-MM-DD

## Why Needed
<Why this change is required>

## Objective
<Expected outcome>

## Scope
- <In-scope item>

## Non-Goals
- <Out-of-scope item>

## Target Files
- <path/to/file>

## Verification
- .\venv\Scripts\python.exe .\tools\run_ci.py frontend
- .\venv\Scripts\python.exe .\tools\run_ci.py unit
- .\venv\Scripts\python.exe .\tools\run_ci.py e2e

## Rollback
<Rollback plan>

## Completion Artifact
<What proves completion>
```

## Task Numbering
Task files use sequential T-prefixed numbers without leading zeros (T1, T2, T17, T87, T88, etc.). To find the next task number, scan `docs/workflow/done/` for the highest numbered task file and increment by one.

## Task Handling Protocol
1. Before implementation:
- Ensure the task file exists in docs/workflow/tasks/.
- Ensure the task file follows the mandatory template exactly.
- Ensure no custom lifecycle metadata fields are present.

2. During implementation:
- Keep task file updated with verification commands/results.
- Keep scope minimal; do not widen task intent.

3. On completion:
- Run `.\venv\Scripts\python.exe .\tools\run_ci.py frontend`.
- Run `.\venv\Scripts\python.exe .\tools\run_ci.py unit`.
- Run `.\venv\Scripts\python.exe .\tools\run_ci.py e2e`.
- Add an entry to current monthly file in docs/workflow/changelog/.
- Ensure `Why Needed` remains accurate for the shipped change.
- Update task metadata and completion notes.
- Move the task file from docs/workflow/tasks/ to docs/workflow/done/.

## Tournament Feedback Cycle
When the operator provides direct feedback from tournament operation:

1. Capture the observations in `docs/FEEDBACK.md`, preserving the operator's
   report and separating verified behavior from hypotheses.
2. Derive confirmed strengths, observed friction, non-goals, and prioritized
   actionable improvements. Make each selected action concrete enough to be
   handled as one task.
3. Handle each selected priority through the normal task lifecycle above.
4. Record each outcome in `docs/FEEDBACK.md`, including the task link,
   measurements or behavior change, and deferred questions.
5. When the selected priorities are complete or explicitly deferred, add a
   cycle-closure section and move the sheet to
   `docs/workflow/archive/YYYY-MM-DD_short-title.md`.
6. Start a later cycle with a new `docs/FEEDBACK.md`; never overwrite a dated
   archive or use the archive as an active backlog.

## Changelog Enforcement
- Changelog is append-only.
- One completion event per entry.
- Include: date, task id/link, outcome summary, files changed, validation result, residual risk.
- Changelog file has NO file ending. This is by design and to protect changelogs from boundary checks done to other markdown files.
- DO NOT add a file ending to the changelog file, nor start new changelog files without explicit approval.

## Validation Contract
- Mandatory completion gate:
  - .\venv\Scripts\python.exe .\tools\run_ci.py frontend
  - .\venv\Scripts\python.exe .\tools\run_ci.py unit
  - .\venv\Scripts\python.exe .\tools\run_ci.py e2e
- Execute gates through the shared runner; do not reconstruct CI commands or
  infer that quality checks ran from configuration. Direct focused commands
  are useful during development but are not completion evidence.
- Execute documented validation commands verbatim; do not add PowerShell call
  operators or other command transformations.
- Unit and E2E gates are independent and both are required. Targeted tests,
  build checks, and linting do not replace either gate.
- Run markdown boundary validation when docs are touched:
  - .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
- Run targeted or full tests for implementation changes per task verification section.

## Anti-Patterns
- Moving a task to docs/workflow/done/ before all shared-runner stages pass.
- Closing a task without moving it to docs/workflow/done/.
- Recording completion without test evidence.
- Completing a task file without an explicit `Why Needed` section.
- Requiring universal human scorecards that are disconnected from reusable
  feedback or meaningful validation evidence.
- Using `Status`, `Priority`, or any custom lifecycle metadata in task files.
- Reintroducing backlog or in-progress index ceremony.
- Bundling multiple unrelated tasks into one task file.