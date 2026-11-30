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

# T70 Add Ruff Quality Gate

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
Black enforces formatting but does not detect unused or late imports, common
Python defects, or unsafe code patterns, so invalid Python can currently pass
the repository's quality gate.

## Objective
Add Ruff as a project development dependency, configure a focused correctness
and import ruleset, resolve current findings, and enforce Ruff from the boundary
unit tests and Docker unit-test environment.

## Scope
- Add Ruff to the development dependency group and configure its rules.
- Fix existing Ruff findings under `app/` and `tests/`.
- Enforce `ruff check app tests` in the boundary unit suite.
- Ensure the Docker unit-test target installs and runs the quality gate.
- Align developer setup and quality documentation with Ruff.

## Non-Goals
- Replace Black or introduce custom formatting rules.
- Lint Python files outside `app/` and `tests/`.
- Add unrelated quality tooling.

## Target Files
- `pyproject.toml`
- `Dockerfile`
- `docs/GETTING_STARTED.md`
- `docs/QUALITY.md`
- `tests/test_refactor_boundaries.py`
- Python files under `app/` and `tests/`
- Workflow records

## Verification
- `.\venv\Scripts\python.exe -m ruff check app tests`
  - Passed: all checks passed.
- `.\venv\Scripts\python.exe -m black --check app tests`
  - Passed: all 104 Python files would remain unchanged.
- `.\venv\Scripts\python.exe -m unittest discover .\tests\`
  - Passed: 196 tests.
- Unit-test Docker target
  - Passed: all 196 tests, including the Ruff boundary.
- CI-equivalent migrated Chromium E2E suite
  - Passed: all 8 scenarios.
- Markdown and done-task boundary validation
  - Passed: 1 test each.
- `git diff --check`
  - Passed before bookkeeping finalization.

## Rollback
Remove the Ruff dependency, configuration, boundary enforcement, documentation,
and focused source fixes, then restore the pre-task behavior.

## Completion Artifact
`ruff check app tests` passes locally and from the Docker unit-test image. The
full unit and migrated Chromium E2E gates pass with Black and Ruff enforced
together.
