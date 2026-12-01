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
# T88 Stabilize E2E Session Lifecycle

## Metadata
- Owner: unassigned
- Created: 2026-12-01
- Updated: 2026-12-01

## Why Needed
Repeated full E2E runs still produce intermittent 401 responses during protected
mutations and inconsistent tournament create response handling. Prior T87
timing fixes did not prove stable shared session ownership or full-suite
repeatability. The reproduced 401s were validly signed operator cookies that
ItsDangerous rejected with `Signature age -1 < 0 seconds` after a one-second
clock correction.

## Objective
Remove the session clock-skew rejection, harden E2E fixture isolation and
response handling, and prove the complete suite repeatedly.

## Scope
- Prove the 401 source with request and signature evidence.
- Allow bounded clock skew without accepting expired sessions.
- Isolate browser and helper API sessions and assert protected responses.
- Stress-run the complete Chromium suite repeatedly.

## Non-Goals
- Weaken authentication or make mutation routes public.
- Hide errors with blind retries or sleeps.
- Treat one targeted test pass as sufficient.

## Target Files
- app/
- tests/e2e/
- docs/
- docs/workflow/

## Verification
- Reproduced with the exact command
  `.\venv\Scripts\python.exe -m pytest .\tests\e2e\`.
- Server diagnostics proved the request carried the operator cookie and that
  the only rejection reason was `SignatureExpired: Signature age -1 < 0
  seconds`.
- Added focused tests proving two seconds of future skew is accepted, six
  seconds is rejected, and expired sessions remain rejected.
- The exact full E2E command passed five consecutive complete runs after the
  runtime fix.
- The coverage-enabled full unit gate passed 237 tests.
- Coverage passed at 88.57% against the configured 87.00% floor.
- The mandatory Chromium command
  `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium`
  passed all 14 scenarios.

## Rollback
Restore the previous fixture and session implementation and keep T88 active
if repeated full-suite evidence does not pass.

## Completion Artifact
Browser authentication is established through the browser network stack.
Setup and teardown use an independently authenticated Playwright API context,
so PUBLIC-boundary logout tests cannot clear fixture credentials. Protected
creation paths assert status and response text before parsing IDs. Operator
session verification permits only five seconds of positive signed-timestamp
skew while continuing to reject expired and excessive-future tokens.
