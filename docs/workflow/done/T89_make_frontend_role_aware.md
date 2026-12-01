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
# T89 Make Frontend Role Aware

## Metadata
- Owner: unassigned
- Created: 2026-12-01
- Updated: 2026-12-01

## Why Needed
The frontend currently presents tournament setup and operation controls to
PUBLIC visitors even though the API correctly requires the OPERATOR role for
those mutations. This creates dead controls, exposes an operator-oriented
workspace to spectators, and makes the public experience less clear.

## Objective
Adapt navigation, routes, copy, and controls to the current session role so
PUBLIC sees player registration and tournament displays while OPERATOR retains
the full tournament desk.

## Scope
- Load the operator session before rendering the application shell.
- Show role-appropriate navigation, overview content, and tournament links.
- Keep public player creation while hiding player and tournament mutation UI.
- Route public visitors away from tournament operation views.
- Add focused unit/E2E coverage for public and operator frontend behavior.

## Non-Goals
- Changing API authorization, cookie semantics, or SQLAdmin protection.
- Removing the intentionally public player-creation endpoint.
- Redesigning the tournament display or pairing domain behavior.

## Target Files
- `app/static/index.html`
- `app/static/router.js`
- `app/static/app.js`
- `app/static/players.js`
- `app/static/tournaments.js`
- `app/static/display.js`
- `app/static/styles/overview.css`
- `tests/test_app.py`
- `tests/e2e/test_application.py`
- `tests/e2e/test_frontend_modules.py`
- `README.md`

## Verification
- `docker compose run --rm biome` passed all 12 browser modules.
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed 237 tests.
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.57% coverage.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed
  all 15 scenarios against a rebuilt, migrated Compose stack.

## Rollback
Restore the shared navigation and ungated frontend views; server-side
authorization remains intact.

## Completion Artifact
PUBLIC browser sessions render only registration and read-only tournament
experiences, while OPERATOR sessions retain all existing setup and operation
controls, with browser coverage proving both paths.

The public shell now waits for the session role before routing, hides the
operator manual, uses public-specific overview copy and two-card navigation,
removes player edit controls, omits tournament creation, and sends protected
tournament workspace URLs to the corresponding player display. Role changes
refresh the shell and active route immediately without weakening API
authorization.
