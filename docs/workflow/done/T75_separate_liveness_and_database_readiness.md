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
# T75 Separate Liveness and Database Readiness

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
`/api/health` currently proves only that FastAPI responds while the documented
runtime can continue serving without a reachable or migrated database. Operators
need a separate signal for database-backed readiness without changing the
database-independent liveness check.

## Objective
Keep process liveness database-independent and add a readiness endpoint and
Compose operational check that verify database connectivity and current Alembic
migration heads.

## Scope
- Preserve `/api/health` as the process liveness contract.
- Add `/api/ready` with explicit ready and non-ready responses.
- Fail readiness for an unconfigured or unavailable database and unusable
  migration state.
- Add a distinct Compose readiness check after application startup.
- Document liveness, readiness, and migration-aware operational checks.
- Add focused unit failure-mode and live-container validation.

## Non-Goals
- Distributed tracing or external uptime monitoring.
- Automatically applying migrations during readiness checks.
- Changing application startup to require a database.

## Target Files
- `app/api.py`
- `app/main.py`
- `app/readiness.py`
- `tests/test_readiness.py`
- `docker-compose.yml`
- `docker-compose.ci.yml`
- `.github/workflows/tests.yml`
- `docs/GETTING_STARTED.md`
- `docs/QUALITY.md`
- `docs/workflow/changelog/2026-11`

## Verification
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_readiness.py"
  - Passed: 5 focused readiness contract and failure-mode tests.
- docker compose -f .\docker-compose.yml -f .\docker-compose.ci.yml config --quiet
  - Passed.
- .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
  - Passed: 207 tests, including Ruff, mypy, Black, dependency, and refactor
    boundaries.
- .\venv\Scripts\python.exe -m coverage report
  - Passed: 88.02% branch-aware application coverage; 87.00% floor enforced.
- docker compose -f .\docker-compose.yml exec -T app alembic upgrade head
  - Passed against the live Compose database.
- docker compose -f .\docker-compose.yml run --rm --no-deps readiness
  - Passed against the live migrated application.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 12 Chromium scenarios.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
  - Passed: 1 documentation boundary test.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_done_task_evaluation_boundaries.py"
  - Passed: 1 done-task evaluation boundary test.

## Rollback
Remove the readiness endpoint, migration-state checker, Compose readiness
service, tests, and documentation updates while retaining the original
database-independent `/api/health` behavior.

## Completion Artifact
The application exposes distinct liveness and database readiness endpoints,
Compose and documentation provide separate checks, and focused failure-mode
tests plus both mandatory full quality gates pass. `/api/health` remains
available without a database, while `/api/ready` verifies database connectivity
and exact Alembic head equality. The Compose readiness service and CI run the
same live check after migrations.

## Completion Notes
Readiness reports stable, non-sensitive `unconfigured`, `unavailable`,
`unavailable migration state`, or `outdated` distinctions with HTTP 503.
Startup intentionally remains non-fatal without PostgreSQL. The existing local
PostgreSQL volume was already migrated, so live success was verified without
destroying persistent data; the unmigrated and unavailable branches are covered
with focused unit tests.
