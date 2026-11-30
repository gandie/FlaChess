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

# T65 Add Manual GitHub Test Workflows

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
Fla Chess needs reproducible GitHub-hosted verification before automated pull
request triggers are enabled. Unit and browser tests must be runnable
independently without repeating Python dependency or Playwright browser
downloads on every run.

## Objective
Add manually triggered GitHub Actions jobs that build cached Docker test
environments and run unit and end-to-end suites as independent jobs.

## Scope
- Add Docker targets for unit and Chromium end-to-end test dependencies.
- Add a CI Compose override for the E2E application and database.
- Add a manually triggered GitHub Actions workflow with independent jobs.
- Document CI usage, caching, and later pull request enablement guidance.

## Non-Goals
- Trigger tests automatically for pull requests or pushes.
- Change application behavior or test coverage.
- Publish container images or deployment artifacts.

## Target Files
- `.dockerignore`
- `Dockerfile`
- `docker-compose.yml`
- `docker-compose.ci.yml`
- `.github/workflows/tests.yml`
- `docs/E2E_TESTING.md`
- Workflow records

## Verification
- `.\venv\Scripts\python.exe -m unittest discover .\tests\`
  - Passed: 194 tests.
- `.\venv\Scripts\python.exe -m unittest discover -s tests -p
  "test_markdown_boundaries.py"`
  - Passed: 1 test.
- `docker build --target unit-tests --tag fla-chess:unit-tests .`
  - Passed.
- `docker run --rm fla-chess:unit-tests`
  - Passed: 194 tests.
- `docker build --target e2e-tests --tag fla-chess:e2e-tests .`
  - Passed, including Playwright system dependencies and Chromium installation.
- Docker Compose CI app/PostgreSQL startup, migration, and E2E run
  - Passed: all 8 Chromium scenarios.
- `docker compose -p fla-chess-ci -f docker-compose.yml -f
  docker-compose.ci.yml config --quiet`
  - Passed.
- `git diff --check`
  - Passed.

## Rollback
Remove the workflow and CI Compose override, then restore the production-only
Dockerfile and existing Docker/test documentation.

## Completion Artifact
A manual GitHub Actions workflow exposes independent unit and E2E jobs, with
Docker BuildKit caching pip-installed layers and the installed Playwright
Chromium browser between runs. Local container execution validated the same
unit and E2E entry points configured for GitHub Actions.
