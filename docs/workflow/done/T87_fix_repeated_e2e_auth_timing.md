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
# T87 Fix Repeated E2E Authentication Timing

## Metadata
- Owner: unassigned
- Created: 2026-12-01
- Updated: 2026-12-01

## Why Needed
Repeated Chromium E2E runs can receive `401 Unauthorized` during setup and then
time out waiting for operator controls. A passing single run is insufficient if
session state, cleanup, or navigation leaves repeated runs nondeterministic.

## Objective
Reproduce the repeated-run failure, identify the root cause, and make the
operator E2E journey reliable without weakening authentication behavior.

## Scope
- Reproduce the reported operation-workflow timeout and preceding 401.
- Trace browser-session, API fixture, teardown, and UI navigation interactions.
- Fix the smallest responsible code or test harness surface.
- Add focused regression coverage for the failure mode.

## Non-Goals
- Change the PUBLIC/OPERATOR authorization policy.
- Add retries that conceal route, session, or cleanup failures.
- Redesign the E2E suite.

## Target Files
- app/
- tests/e2e/
- docs/workflow/

## Verification
- Reproduced the reported timeout on the first targeted operation-workflow run.
- Confirmed the two registration POSTs succeeded but the section POST never
  occurred because an asynchronous workspace refresh invalidated the form
  before its submit completed.
- The corrected targeted scenario passed three consecutive Chromium runs.
- Biome passed all 12 frontend modules.
- The coverage-enabled unit gate passed all 234 tests.
- Coverage passed at 88.59% against the configured 87.00% floor.
- The full Chromium E2E gate passed all 14 scenarios.

## Rollback
Restore the prior session or fixture implementation and remove the focused
regression test if the fix does not prove repeatable behavior.

## Completion Artifact
The host E2E process loads the same repository `.env` as Compose, verifies the
OPERATOR session immediately after login, serializes registration actions, and
keeps tournament workspaces inert during preserved-view refreshes. The
operation workflow waits for and validates each protected mutation response.
Repeated targeted and full E2E runs provide the regression evidence.
