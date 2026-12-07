# T101 Measure Result Entry Network Work

## Metadata
- Owner: unassigned
- Created: 2026-12-07
- Updated: 2026-12-07

## Why Needed
The first live tournament reported slow-connectivity concerns around entering
game results, but the current request count, payload sizes, and elapsed time
are unknown. Improvements need a measured baseline so they reduce actual
network work without weakening result or standings consistency.

## Objective
Measure one normal game-result save through the real browser workflow, persist
the result, and derive focused improvements from the observed request and
response profile.

## Scope
- Measure API request count, request bytes, response bytes, and elapsed time for
  a normal result save.
- Compare operation response size with and without player avatars.
- Preserve the measurement method and results in repository documentation.
- Implement the smallest network improvements justified by the baseline.
- Add focused regression coverage for the changed save workflow.

## Non-Goals
- Simulating weak internet as a predictive latency model.
- Changing result validation or standings semantics.
- Addressing unrelated result-entry recovery behavior.

## Target Files
- `docs/FEEDBACK.md`
- `app/static/operations.js`
- `app/static/standings.js`
- `tests/e2e/test_operation_workflows.py`
- `tests/test_pairing_operator_journey.py`
- `docs/workflow/done/T101_measure_result_entry_network.md`
- `docs/workflow/changelog/2026-12`

## Verification
- Focused Playwright result-entry measurement passed twice, with 2 requests
  and 640 response-body bytes after optimization.
- Markdown boundaries passed with 2 tests.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed strict typing and
  all 287 tests at 93.58% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed migration,
  drift, readiness, and all 15 Chromium scenarios.

## Rollback
Restore the prior result-save workflow, remove the measurement coverage and
documentation, and return this task and changelog records to their pre-change
state.

## Completion Artifact
A reproducible browser measurement and persistent baseline in `docs/FEEDBACK.md`.
The normal save fell from 4 requests and 2,291 B of response bodies to 2
requests and 640 B without avatars; with the tiny avatar fixture it fell from
6,179 B to 640 B. The browser now merges the PATCH response into existing
operation state and renders the standings recompute response directly. The E2E
measurement asserts that only the game PATCH and standings recompute requests
occur for an existing result save.
