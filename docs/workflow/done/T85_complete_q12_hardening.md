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
# T85 Complete Q-12 Hardening and Acceptance Proof

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
The Q-12 implementation steps are shipped, but the final acceptance proof still
needs a live PUBLIC/OPERATOR cross-surface scenario and explicit production
guidance and tests for security configuration wiring.

## Objective
Complete deployment hardening documentation, prove the full role boundary across
API, SQLAdmin, and browser surfaces, and close Q-12.

## Scope
- Add production secret, HTTPS, cookie, and rotation guidance.
- Test local and container security configuration wiring.
- Add live Chromium proof for public reads/player creation, blocked PUBLIC
  mutations/admin, and preserved operator mutations/admin access.
- Mark the role plan and Q-12 acceptance criteria complete.

## Non-Goals
- Reopening role semantics or adding accounts/OAuth/SSO.
- Implementing infrastructure-level TLS termination or rate limiting.
- Adding multi-operator identity or audit semantics.

## Target Files
- `.env.example`
- `docker-compose.yml`
- `Dockerfile`
- `docs/GETTING_STARTED.md`
- `docs/ROLES.md`
- `docs/QUALITY.md`
- `tests/test_auth.py`
- `tests/e2e/test_application.py`

## Verification
- `docker compose run --rm biome` passed all 12 browser modules.
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed (234 tests).
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.59% coverage.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  14 scenarios against a rebuilt, migrated Compose stack.
- The GitHub unit image was rebuilt and its exact unit/coverage commands passed
  after adding `.env.example` and `docker-compose.yml` to test-image inputs.

## Rollback
Restore the previous Q-12 status and remove only the final acceptance tests and
deployment documentation. Existing authentication and authorization behavior
does not require database rollback.

## Completion Artifact
Documentation defines production secret/TLS/rotation operation, configuration
wiring is tested, and live browser/API/admin proof demonstrates every Q-12
acceptance criterion before the quality audit is marked complete.
