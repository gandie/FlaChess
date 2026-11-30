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
# T82 Enforce API Mutation Authorization

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
T81 established operator sessions, but existing mutation APIs are still reachable
by PUBLIC requests. Q-12 requires a server-enforced authorization boundary that
preserves only login and player creation as public mutations.

## Objective
Make every mutation under `/api` operator-only by default while retaining public
operator login and player creation.

## Scope
- Add one centralized default-deny mutation authorization boundary.
- Allow only `POST /api/auth/login` and `POST /api/players` without a session.
- Return JSON `401` before route or database work for protected PUBLIC requests.
- Add route-inventory and behavior tests for all mutation boundaries.
- Update affected test and E2E authentication setup.

## Non-Goals
- Protecting SQLAdmin.
- Adding frontend login or role-aware controls.
- Changing the role matrix or introducing new public mutations.

## Target Files
- `app/auth.py`
- `app/routes/auth.py`
- `tests/test_auth.py`
- `tests/authentication.py`
- Affected API and E2E tests
- `docs/ROLES.md`
- `docs/GETTING_STARTED.md`
- `.github/workflows/tests.yml`
- `docker-compose.ci.yml`

## Verification
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed (232 tests).
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.59% coverage.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  12 scenarios against a rebuilt, migrated Compose stack.

## Rollback
Remove the centralized mutation guard and restore tests to the T81 state while
retaining the operator session foundation.

## Completion Artifact
The registered route matrix proves only login and player creation are public
mutations; PUBLIC requests receive JSON `401` for every other API mutation while
authenticated operator workflows continue to pass.
