# LLLars Workflow Bookkeeping

## Purpose
This folder is the canonical bookkeeping surface for implementation work.

## File Map
- `tasks/`: active and queued task files.
- `done/`: completed task files moved from `tasks/`.
- `changelog/`: append-only change log files.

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