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

# T94 Add Player Creation Rate Limiting

## Metadata
- Owner: unassigned
- Created: 2026-12-02
- Updated: 2026-12-02

## Why Needed
Public player creation currently permits an unbounded stream of requests from
one client address, allowing scripts to flood the player registry.

## Objective
Limit anonymous player creation attempts per client address with an in-memory
sliding window, defaulting to five requests per minute while remaining
configurable through the deployment environment.

## Scope
- Add FastAPI-native middleware for `POST /api/players`.
- Return a clear 429 response with retry guidance when the limit is exceeded.
- Support deployment configuration and document its defaults.
- Add focused configuration and request-level tests.

## Non-Goals
- Persist rate-limit state across processes or restarts.
- Add a shared distributed rate-limit service.
- Rate-limit unrelated read or operator workflows.

## Target Files
- `app/rate_limiting.py`
- `app/main.py`
- `tests/test_rate_limiting.py`
- `.env.example`
- `docker-compose.yml`
- `docs/GETTING_STARTED.md`
- `docs/workflow/changelog/2026-12`
- `docs/workflow/done/T94_add_player_creation_rate_limiting.md`

## Verification
- `.\venv\Scripts\python.exe -m unittest -v tests.test_rate_limiting` passed
  all 9 focused tests.
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed all 251 tests.
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.76%.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  15 scenarios against the rebuilt, migrated, healthy Compose stack.
- Markdown and done-task evaluation boundaries passed as part of the full unit
  gate.

## Rollback
Remove the player-creation middleware, configuration wiring, tests, and
documentation from this task.

## Completion Artifact
Anonymous player creation returns 429 with `Retry-After` after the configured
per-address limit and an intentionally non-specific `detail` message, then
succeeds again after the sliding window expires. Authenticated operator requests
remain unaffected.
