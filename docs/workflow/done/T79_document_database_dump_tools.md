---
agent_evaluation:
  version: 1
  evaluator: human_operator
  evaluated_at: 2026-11-30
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
# T79 Add PostgreSQL Dump and Restore Tools

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
PostgreSQL persists tournament data, but operators currently have no repository
tool or documented commands for exporting and importing a SQL dump.

## Objective
Provide a small PowerShell wrapper and operator examples for PostgreSQL SQL dump
export and import without defining a production backup strategy.

## Scope
- Add a PowerShell helper that exports and imports SQL dumps through the
  PostgreSQL Compose service.
- Document helper usage, equivalent direct commands, and retention/recovery
  considerations as operator suggestions.
- Add focused tests for the helper and close Q-11 in the quality audit.

## Non-Goals
- Scheduled backups, backup storage, encryption, or rotation automation.
- A production retention policy or managed backup service.
- Automatic restoration of a disposable database.

## Target Files
- `.gitignore`
- `tools/database_dump.ps1`
- `tests/test_database_tools.py`
- `docs/GETTING_STARTED.md`
- `docs/QUALITY.md`
- `docs/workflow/changelog/2026-11`

## Verification
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_database_tools.py"
  - Passed: 5 focused database tool contract tests.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
  - Passed: 1 documentation boundary test.
- .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
  - Passed: 217 tests, including Ruff, mypy, Black, dependency, coverage, and
    refactor boundaries.
- .\venv\Scripts\python.exe -m coverage report
  - Passed: 88.22% branch-aware application coverage; 87.00% floor enforced.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 12 Chromium scenarios against the reachable Compose stack.
- PowerShell parser validation for `tools/database_dump.ps1`
  - Passed without parse errors.

## Rollback
Remove the dump helper, related tests and documentation, and restore Q-11 to its
pending state.

## Completion Artifact
Operators can export a plain SQL dump and import it into a clean reachable
PostgreSQL Compose service using documented helper and direct commands.

## Completion Notes
The helper follows the existing PowerShell database tool style and keeps
credentials fixed to the documented development Compose values. Exports use
plain SQL without ownership or privilege statements, while imports stop on the
first SQL error. The repository ignores the example `backups/` directory and
documents that scheduling, retention, storage, encryption, and recovery
ownership remain deployment decisions.
