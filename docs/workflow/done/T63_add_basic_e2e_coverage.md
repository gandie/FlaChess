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

# T63 Add Basic E2E Coverage

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
The application now has Playwright infrastructure but no browser-level tests
that prove the operator UI still works and remains usable as runtime code and
styles evolve.

## Objective
Add focused Playwright coverage for the core UI shell, operator workflow, and
responsive layout, supported by stable test hooks and end-to-end testing
documentation.

## Scope
- Add resilient `data-testid` hooks where semantic selectors are insufficient.
- Cover application loading, navigation, system health, tournament creation,
  player creation, and mobile layout.
- Document installation, startup, execution, selector, waiting, and debugging
  conventions.

## Non-Goals
- Cover every tournament format or lifecycle transition in the browser suite.
- Replace API or unit coverage with end-to-end tests.
- Add pixel-perfect screenshot baselines.

## Target Files
- `app/static/index.html`
- `app/static/app.js`
- `app/static/render.js`
- `app/static/players.js`
- `app/static/tournaments.js`
- `tests/e2e/`
- `docs/E2E_TESTING.md`
- `docs/GETTING_STARTED.md`
- `README.md`
- Workflow records

## Verification
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 3 Chromium scenarios.
- .\venv\Scripts\python.exe -m unittest discover .\tests\
  - Passed: 194 tests.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
  - Passed: 1 test.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_done_task_evaluation_boundaries.py"
  - Passed: 1 test.
- `git diff --check`
  - Passed before task finalization.
- Database cleanup verification
  - Confirmed zero remaining `E2E Player` and `E2E Tournament` records.

## Rollback
Remove the new E2E scenarios, test hooks, and documentation; no persisted data
migration is introduced.

## Completion Artifact
The documented Chromium suite passes against a migrated running application
and proves core function plus desktop/mobile UI contracts without static waits.
The workflow scenario creates unique records through the UI and removes them in
`finally` blocks; the E2E guide documents setup, selection, waiting, tracing,
visual assertions, and shared-environment precautions.
