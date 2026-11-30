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

# T72 Add Static Type Checking

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
Domain and database code rely on structured types, but the current quality
gates do not detect contract drift, invalid nullable assumptions, or newly
introduced type errors.

## Objective
Establish a strict mypy baseline for application code and make static type
checking a required local, container, and CI quality gate.

## Scope
- Add mypy as an exactly pinned development dependency.
- Type-check application code with a strict configuration in `pyproject.toml`.
- Fix application annotations and narrowly document unavoidable external gaps.
- Add the type check to unit boundaries, Docker quality gates, and setup docs.

## Non-Goals
- Type-check every test module.
- Introduce broad `Any` casts or global suppression of type errors.
- Add a second static type checker.

## Target Files
- `pyproject.toml`
- `app/`
- `.github/workflows/tests.yml`
- `tests/test_refactor_boundaries.py`
- `docs/GETTING_STARTED.md`
- `docs/QUALITY.md`
- Workflow records

## Verification
- `.\venv\Scripts\python.exe -m mypy app`
  - Passed: 65 application files with strict mode and error codes enabled.
- `.\venv\Scripts\python.exe -m pip check`
  - Passed: no broken requirements found.
- Refactor boundary validation
  - Passed: 7 tests, including the new mypy subprocess gate.
- Docker unit image type and test gates
  - Passed: strict mypy over 65 application files and all 200 unit tests.
- .\venv\Scripts\python.exe -m unittest discover .\tests\
  - Passed: 200 tests.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 8 migrated Chromium scenarios.
- Ruff, Black, workflow boundary, and patch checks
  - Passed: all 104 Python files are formatted; application and tests pass
    Ruff; Markdown and done-task evaluation boundaries pass; the patch has no
    whitespace errors.

## Rollback
Remove the mypy dependency, configuration, boundary invocation, documentation,
and application annotation changes introduced by this task.

## Completion Artifact
Strict application type checking passes locally and through the Docker unit
target; the unit boundary fails on new mypy errors; full unit and Chromium E2E
suites pass with no external-library suppressions required.
