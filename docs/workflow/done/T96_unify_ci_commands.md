# T96 Unify Local and CI Test Commands

## Metadata
- Owner: unassigned
- Created: 2026-12-02
- Updated: 2026-12-02

## Why Needed
CI currently defines the canonical frontend, unit, migration, readiness, and
E2E command sequence directly in its workflow. Humans and agents cannot execute
that same sequence through one local entry point, so local validation can drift
from CI orchestration. After adding the runner, agent instructions also needed
to use it for completion gates rather than continuing to prescribe direct
commands as a second source of truth.

## Objective
Create one cross-platform runner that executes the complete CI-equivalent test
workflow locally and make GitHub Actions call the same runner for each
independent stage.

## Scope
- Add a Docker-backed Python CI runner with full and per-stage modes.
- Move frontend, unit, database migration/readiness, and Chromium E2E command
  orchestration into the runner.
- Update the GitHub Actions workflow to invoke the shared runner.
- Make active agent and skill instructions invoke the shared runner stages.
- Add focused boundary tests and usage documentation.
- Make current user documentation explain every stage and link to its source.

## Non-Goals
- Replacing GitHub Actions job parallelism.
- Changing application behavior or test assertions.
- Adding a second dependency-management source.

## Target Files
- `tools/run_ci.py`
- `Dockerfile`
- `.dockerignore`
- `.github/workflows/tests.yml`
- `tests/test_database_tools.py`
- `tests/test_deployment.py`
- `tests/test_ci_runner.py`
- `tests/test_refactor_boundaries.py`
- `README.md`
- `docs/GETTING_STARTED.md`
- `docs/E2E_TESTING.md`
- `docs/workflow/README.md`
- `AGENTS.md`
- `.github/agents/`
- `.github/skills/`
- `docs/workflow/changelog/2026-12`

## Verification
- `.\venv\Scripts\python.exe .\tools\run_ci.py` passed Biome, the 285-test
  unit/coverage image, migrations, migration-head and drift checks, readiness,
  and all 15 Chromium E2E scenarios; the isolated Compose stack was removed.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed all 285 unit tests
  at 93.58% coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed all 15 scenarios.
- Markdown boundary and shared-command documentation tests passed.

## Rollback
Restore the command orchestration to the GitHub Actions workflow and remove the
shared runner, focused tests, and documentation changes.

## Completion Artifact
`tools/run_ci.py` now owns the frontend, unit, and E2E command orchestration.
GitHub Actions and active agent instructions invoke the same runner with
explicit stage names. Direct commands remain documented only for focused
development cycles, and the documented all-stage local command completed.
