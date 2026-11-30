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
# T77 Replace Runtime Asserts with Domain Errors

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
Pairing code uses assertions for required invariants. Python removes those
checks in optimized mode, which can allow malformed pairing or persistent state
to continue without a stable domain error.

## Objective
Replace all production pairing assertions with explicit domain validation and
prove that normal and optimized Python produce the same tested outcomes.

## Scope
- Replace the production assertions in `app/pairing/` with existing pairing
  domain error types.
- Add focused tests for every replaced validation branch.
- Close the Q-09 quality item with verified outcome details.

## Non-Goals
- Rewriting pairing policy or HTTP error-response architecture.
- Changing pairing algorithms or their accepted inputs.

## Target Files
- `app/pairing/`
- `tests/test_pairing_common.py`
- `tests/test_pairing_generation_routes.py`
- `tests/test_pairing_knockout.py`
- `tests/test_pairing_round_robin.py`
- `docs/QUALITY.md`
- `docs/workflow/changelog/2026-11`

## Verification
- .\venv\Scripts\python.exe -O -m unittest tests.test_pairing_common tests.test_pairing_generation tests.test_pairing_generation_routes tests.test_pairing_round_robin tests.test_pairing_knockout
  - Passed: 56 focused pairing tests under optimized Python.
- .\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\
  - Passed: 214 tests, including Ruff, mypy, Black, dependency, coverage, and
    refactor boundaries.
- .\venv\Scripts\python.exe -m coverage report
  - Passed: 88.13% branch-aware application coverage; 87.00% floor enforced.
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 12 Chromium scenarios.

## Rollback
Restore the previous assertion checks and their associated regression tests if
the explicit domain validation causes an incompatible error contract.

## Completion Artifact
`app/pairing/` contains no production assertions, every former assertion branch
raises a pairing domain error with focused coverage, and normal and optimized
Python validation match.

## Completion Notes
All five former assertion sites now use `PairingGenerationError` or
`RoundRobinPairingError` with stable messages. Focused tests cover missing
planned counts, empty knockout structural byes, malformed round-robin schedule
pairs, and malformed plan pairs. A source-AST regression test rejects any
production assertion.
