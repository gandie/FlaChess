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
# T81 Add Operator Session Foundation

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
The approved Q-12 contract requires one shared operator session before API
mutations and SQLAdmin can be protected. Fla Chess currently has no validated
operator configuration or authentication endpoints.

## Objective
Add fail-closed operator security configuration and a signed HTTP-only cookie
session with login, session-status, and logout endpoints.

## Scope
- Validate operator password, session secret, and secure-cookie configuration
  when a database-backed app starts.
- Add signed operator session creation, decoding, and cookie handling.
- Add public login and session-status endpoints plus authenticated logout.
- Wire development environment and Compose examples.
- Add focused authentication and startup tests.

## Non-Goals
- Protecting existing mutation APIs.
- Protecting SQLAdmin.
- Changing frontend navigation or adding an operator login form.
- Adding accounts, role records, OAuth, or an identity provider.

## Target Files
- `app/auth.py`
- `app/routes/auth.py`
- `app/main.py`
- `app/api.py`
- `.env.example`
- `docker-compose.yml`
- `pyproject.toml`
- `tests/test_auth.py`
- `tests/test_app.py`
- `tests/test_player_crud.py`
- `docs/GETTING_STARTED.md`
- `docs/ROLES.md`

## Verification
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed (229 tests).
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.57% coverage.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  12 scenarios against a rebuilt, migrated Compose stack.

## Rollback
Remove the operator authentication module, routes, middleware, configuration,
tests, and deployment examples while leaving the role contract unchanged.

## Completion Artifact
A database-backed application fails startup without valid operator security
configuration, and browser-compatible login, status, and logout endpoints manage
a signed HTTP-only operator cookie without protecting downstream APIs yet.
