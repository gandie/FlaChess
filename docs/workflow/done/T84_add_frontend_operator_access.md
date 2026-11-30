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
# T84 Add Frontend Operator Access

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
The server enforces operator sessions, but the current frontend has no explicit
way to acquire the role, understand its state, or reach SQLAdmin. Public visitors
also need distinct feedback when an operator-only request returns `401`.

## Objective
Add a restrained System-page operator access flow backed by centrally cached
session state while preserving public reads and player creation.

## Scope
- Load operator session role centrally from `/api/auth/session`.
- Add System-page login, role display, logout, and operator-only SQLAdmin link.
- Normalize `401` responses as authentication-required errors.
- Add focused browser E2E coverage for public and operator System behavior.
- Keep existing public navigation and player creation available.

## Non-Goals
- Redesigning the application shell or tournament workflows.
- Adding role-aware hiding to every operator control.
- Changing API authorization, SQLAdmin authorization, or cookie semantics.

## Target Files
- `app/static/auth.js`
- `app/static/api.js`
- `app/static/app.js`
- `app/static/styles/overview.css`
- `tests/e2e/test_application.py`
- `tests/e2e/test_frontend_modules.py`
- `docs/ROLES.md`
- `docs/GETTING_STARTED.md`

## Verification
- `docker compose run --rm biome` passed all 12 browser modules.
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed (233 tests).
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.59% coverage.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  13 scenarios against a rebuilt, migrated Compose stack.

## Rollback
Remove the frontend auth-state module and System operator card, and restore the
generic API error mapping; server authorization remains unchanged.

## Completion Artifact
The System page lets PUBLIC sign in, shows the current role, lets OPERATOR sign
out and open `/admin`, and reports protected-action `401` responses as an
authentication-required state without blocking public reads or player creation.
