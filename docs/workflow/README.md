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
3. Run the coverage-enabled full unit gate and confirm the report passes:
   `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`,
   then `.\venv\Scripts\python.exe -m coverage report`.
4. Run the full Chromium E2E suite against a migrated, reachable development or
   CI-equivalent instance:
   `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium`.
5. Append changelog entry with both gate results.
6. Move completed task file from `tasks/` to `done/`.

The coverage-enabled unit and E2E suites are separate, mandatory completion
gates. The unit command executes boundary checks for Ruff, mypy, Black, and
dependency health. Agents must call these commands and not infer completion
from configuration. Targeted tests, Docker builds, and focused browser
scenarios do not replace either gate.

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
- .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
- .\venv\Scripts\python.exe -m coverage report
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium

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