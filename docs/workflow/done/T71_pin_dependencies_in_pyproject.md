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

# T71 Pin Dependencies in Pyproject

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
Open dependency lower bounds allow hosts, CI, and Docker builds to resolve
different direct and transitive package versions over time. Dependency
installation is also invalidated by unrelated application-source changes in
the Docker build.

## Objective
Make `pyproject.toml` the single reviewed source of truth for the complete
Python dependency set and organize Docker layers so unchanged dependency
definitions reuse the dependency installation layer.

## Scope
- Pin the complete runtime, development, and E2E dependency resolution.
- Keep local, Docker, and CI dependency installation driven by
  `pyproject.toml`.
- Add dependency compatibility and pinning boundary checks.
- Update setup and quality documentation for dependency maintenance.
- Cache dependency installation independently from application source copies.

## Non-Goals
- Introduce a separate lock file or lock-management tool.
- Add automatic dependency upgrades.
- Redesign application runtime dependencies.

## Target Files
- `pyproject.toml`
- `Dockerfile`
- `tests/test_refactor_boundaries.py`
- `docs/GETTING_STARTED.md`
- `docs/E2E_TESTING.md`
- `docs/QUALITY.md`
- Workflow records

## Verification
- `.\venv\Scripts\python.exe -m pip install -e ".[dev,e2e]"`
  - Passed with the exact pinned dependency set.
- `.\venv\Scripts\python.exe -m pip check`
  - Passed: no broken requirements found.
- Dependency boundary, Ruff, and Black checks
  - Passed for the implementation and all dependency declarations.
- Docker dependency-layer caching
  - Passed: repeated builds reused runtime and development `pip install` layers.
- .\venv\Scripts\python.exe -m unittest discover .\tests\
  - Passed: 199 tests.
- Pinned Docker unit-test target
  - Passed: 199 tests.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 8 migrated Chromium scenarios.
- Markdown boundary validation
  - Passed: 1 test.

## Rollback
Restore the previous lower-bound dependency declarations and Docker copy order,
and remove the dependency-pinning boundary checks and documentation.

## Completion Artifact
All Python packages resolve from exact pins in `pyproject.toml`; `pip check`,
the Docker cache build, 199 host and container unit tests, and all 8 migrated
Chromium E2E scenarios pass. Dependency installs remain reusable across
application-source-only Docker rebuilds.
