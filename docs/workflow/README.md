# LLLars Workflow Bookkeeping

## Purpose
This folder is the canonical bookkeeping surface for implementation work.

## File Map
- `tasks/`: active and queued task files.
- `done/`: completed task files moved from `tasks/`.
- `changelog/`: append-only change log files.
- `archive/`: dated, completed feedback-cycle sheets.

## Operating Rules
1. Update task file first, including an explicit `Why Needed` section.
2. Run implementation and validations.
3. Run the CI-equivalent frontend, unit, and E2E stages:
   `.\venv\Scripts\python.exe .\tools\run_ci.py frontend`,
   `.\venv\Scripts\python.exe .\tools\run_ci.py unit`, and
   `.\venv\Scripts\python.exe .\tools\run_ci.py e2e`.
4. Record the shared-runner results as completion evidence.
5. Append changelog entry with both gate results.
6. Move completed task file from `tasks/` to `done/`.

These shared-runner stages are mandatory completion gates. They use the same
orchestration as CI, including migration and readiness checks. Direct pytest,
coverage, Ruff, Black, or mypy commands support fast local development but do
not replace the stages.

`frontend` runs pinned Biome; `unit` runs strict typing, boundaries, and branch
coverage; `e2e` provisions clean PostgreSQL, migrations, drift/readiness checks,
Caddy HTTPS, and Chromium. See [the runner](../../tools/run_ci.py) for commands
and [the workflow](../../.github/workflows/tests.yml) for parallel job wiring.

Folder location is the only status protocol:
- `tasks/` means active.
- `done/` means complete.

No protocol extension is allowed:
- Do not add lifecycle metadata fields such as `Status` or `Priority` to task files.
- Completed tasks are accepted by verified evidence and folder location.
- Human feedback is event-driven; do not require a universal scorecard.

## Tournament Feedback Cycle

Use one visible cycle for direct event feedback. The operator owns the
observations; the agent turns them into measured, prioritized implementation
work without treating hypotheses as confirmed requirements.

1. Enter direct feedback from tournament operation in `docs/FEEDBACK.md`.
   Preserve the operator's words and distinguish verified behavior from
   possible causes.
2. Derive a feedback sheet from those observations. Record confirmed strengths,
   observed friction, explicit non-goals, and prioritized actionable
   improvements. Each action must be concrete enough to become a separate task.
3. Handle each selected priority as one normal task in `docs/workflow/tasks/`,
   using the mandatory task lifecycle and shared CI gates.
4. Record each task's outcome in the active feedback sheet: what changed, what
   was measured, links to the task artifact, and any unresolved or deliberately
   deferred question.
5. When the selected priorities are complete or explicitly deferred, add a
   cycle-closure section and archive the sheet as
   `docs/workflow/archive/YYYY-MM-DD_short-title.md`.
6. Start the next cycle with a new `docs/FEEDBACK.md`. The dated archive remains
   the permanent quality artifact; do not overwrite or edit it for later
   events.

The archive is not another backlog. Tasks and active work remain governed only
by `tasks/` and `done/`; the feedback archive preserves product learning and
the evidence trail from observations to shipped changes.

## Mandatory Task Template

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

This file and the bookkeeping skill define the active workflow contract.

## Bookkeeping Skill
Use skill definition at `.github/skills/bookkeeping/SKILL.md` for task handling and completion enforcement.

## Eternal Prompt
Use this prompt at the start of any task session:

```text
Look at task.
Understand task, preferring codebase MCP analysis tools over broad file-by-file reading.
If requirements contain policy ambiguity with multiple valid semantics, run forcing-line-development and stop to ask before encoding behavior.
Ask clarifying questions if needed.
Proceed to implementation.
```