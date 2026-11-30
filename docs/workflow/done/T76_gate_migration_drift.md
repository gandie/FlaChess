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
# T76 Gate Migration Drift

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
The E2E workflow applies migrations, but it does not explicitly prove that a
fresh database reaches the configured Alembic head or that migration state
remains synchronized with SQLAlchemy metadata. Missing or incomplete schema
revisions can therefore pass until deployment or model usage exposes the drift.

## Objective
Add a CI gate that verifies a clean PostgreSQL database reaches `head` and that
Alembic reports no unreviewed metadata drift, with operator documentation for
schema upgrades and verification.

## Scope
- Add an explicit clean-database migration and head verification to CI.
- Add an Alembic metadata drift check to CI.
- Add focused automated checks for the migration contract where practical.
- Document migration creation, upgrade, head, and drift verification.

## Non-Goals
- Destructive downgrade testing.
- Automatic migration generation or application during runtime readiness.
- Changing the persisted schema.

## Target Files
- `.github/workflows/tests.yml`
- `tests/test_database_tools.py`
- `docs/GETTING_STARTED.md`
- `docs/QUALITY.md`
- `docs/workflow/changelog/2026-11`

## Verification
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_database_tools.py"
  - Passed: 4 focused database tool and CI migration-contract tests.
- docker compose -f .\docker-compose.yml -f .\docker-compose.ci.yml config --quiet
  - Passed.
- Clean isolated Compose database:
  - `alembic upgrade head` upgraded all eight revisions.
  - `alembic current --check-heads` reported
    `d3e8f1a6b2c4 (head)`.
  - `alembic check` reported no new upgrade operations.
- .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
  - Passed: 208 tests, including Ruff, mypy, Black, dependency, and refactor
    boundaries.
- .\venv\Scripts\python.exe -m coverage report
  - Passed: 88.02% branch-aware application coverage; 87.00% floor enforced.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 12 Chromium scenarios against the migrated isolated Compose stack.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
  - Passed: 1 documentation boundary test.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_done_task_evaluation_boundaries.py"
  - Passed: 1 done-task evaluation boundary test.

## Rollback
Remove the explicit migration and drift workflow steps and restore the previous
database migration documentation while retaining the existing schema history.

## Completion Artifact
CI fails unless a clean PostgreSQL database upgrades to the Alembic `head` and
`alembic check` finds no schema drift. Documentation describes the same
operator verification path, and the full unit and Chromium E2E gates pass.

## Completion Notes
The CI job now explicitly removes its database volume before startup. The
migration sequence is applied from base to the current head before
`alembic current --check-heads` and `alembic check` run in that order. The
database remains untouched by automatic revision generation.
