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

## Hard Rules
- One task equals one markdown file.
- Active tasks live in docs/workflow/tasks/.
- Completed tasks are moved to docs/workflow/done/.
- No separate in-progress tracking file is used.
- No separate backlog index file is used.
- Each task file must contain a `Why Needed` section explaining why the change is required.
- A task is not complete until changelog entry and validation evidence are recorded.
- A task is not complete until the coverage-enabled full unit gate and report
  pass:
  `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  followed by `.\venv\Scripts\python.exe -m coverage report`.
- A task is not complete until the full E2E suite passes via
  `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` against
  a migrated, reachable development or CI-equivalent instance.
- Folder location is the only status protocol (`tasks/` = active, `done/` = complete).
- No protocol extension is allowed (no custom lifecycle metadata fields such as `Status` or `Priority` in task files).
- Each done task file must include an operator-filled `agent_evaluation` YAML frontmatter block after it is moved into `docs/workflow/done/`.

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
- .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
- .\venv\Scripts\python.exe -m coverage report
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium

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
- Run the coverage-enabled full unit gate and report:
  `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  followed by `.\venv\Scripts\python.exe -m coverage report`.
- Run the full E2E suite and confirm pass against a migrated, reachable local
  or CI-equivalent instance:
  `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium`.
- Add an entry to current monthly file in docs/workflow/changelog/.
- Ensure `Why Needed` remains accurate for the shipped change.
- Update task metadata and completion notes.
- Move the task file from docs/workflow/tasks/ to docs/workflow/done/.
- Add or confirm `agent_evaluation` frontmatter at the top of the done task file.
- Ensure split-score fields exist in two categories:
  - outcome: `correctness`, `scope_discipline`, `validation_trust`
  - collaboration: `ambiguity_handling`, `operator_load`, `trust_delta`

Use this exact template for the `agent_evaluation` frontmatter block in done task files. Do not dare to fill any score values or notes in the template; those are for the human operator to fill after task completion.

```yaml
---
agent_evaluation:
  version: 1
  evaluator: human_operator
  evaluated_at: YYYY-MM-DD
  verdict: accepted
  would_delegate_similar_again: true

  score_scale:
    min: 1
    max: 5
    meaning:
      1: poor
      3: acceptable
      5: excellent

  outcome:
    correctness:
    scope_discipline:
    validation_trust:

  collaboration:
    ambiguity_handling:
    operator_load:
    trust_delta:

  notes: >
    HUMAN NOTES
---
```

## Changelog Enforcement
- Changelog is append-only.
- One completion event per entry.
- Include: date, task id/link, outcome summary, files changed, validation result, residual risk.
- Changelog file has NO file ending. This is by design and to protect changelogs from boundary checks done to other markdown files.
- DO NOT add a file ending to the changelog file, nor start new changelog files without explicit approval.

## Validation Contract
- Mandatory completion gate:
  - .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
  - .\venv\Scripts\python.exe -m coverage report
  - .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
- Execute the gate commands; do not infer that quality checks ran because they
  appear in repository configuration. The coverage-enabled unit command
  invokes unit boundaries for Ruff, mypy, Black, and dependency health.
- Execute documented validation commands verbatim; do not add PowerShell call
  operators or other command transformations.
- Unit and E2E gates are independent and both are required. Targeted tests,
  build checks, and linting do not replace either gate.
- Run markdown boundary validation when docs are touched:
  - .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
- Run done-task evaluation boundary validation when done-task files are touched:
  - .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_done_task_evaluation_boundaries.py"
- Run targeted or full tests for implementation changes per task verification section.

## Anti-Patterns
- Moving a task to docs/workflow/done/ before the coverage-enabled full unit
  gate and report pass.
- Moving a task to docs/workflow/done/ before the full E2E suite passes.
- Closing a task without moving it to docs/workflow/done/.
- Recording completion without test evidence.
- Completing a task file without an explicit `Why Needed` section.
- Leaving a task in done folder without `agent_evaluation` frontmatter in the file.
- Creating invalid YAML frontmatter in task files.
- Using `Status`, `Priority`, or any custom lifecycle metadata in task files.
- Reintroducing backlog or in-progress index ceremony.
- Bundling multiple unrelated tasks into one task file.