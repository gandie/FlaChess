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
# T80 Define Operator and Public Role Contract

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
Q-12 cannot be implemented safely until identity, authorization, session, and
frontend entry-point semantics are explicit. Fla Chess needs a small contract
that protects operations without introducing player accounts or an identity
platform.

## Objective
Record the approved shared-password OPERATOR and default PUBLIC roles, derive the
enforcement mechanics, and define a dependency-ordered implementation plan in
which every step can become one task.

## Scope
- Define the two roles and their complete authorization matrix.
- Specify shared-password, signed HTTP-only session mechanics.
- Define fail-closed configuration, API, SQLAdmin, and frontend boundaries.
- Split Q-12 implementation into independently actionable task-sized steps.

## Non-Goals
- Implementing authentication or authorization.
- Changing runtime defaults, routes, cookies, SQLAdmin, or frontend behavior.
- Adding player accounts, an identity provider, or multiple operator identities.

## Target Files
- `docs/ROLES.md`
- `docs/QUALITY.md`
- `docs/workflow/done/T80_define_operator_public_role_contract.md`

## Verification
- `.\venv\Scripts\python.exe -m unittest discover -s tests -p
  "test_markdown_boundaries.py"` passed (1 test).
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed (217 tests).
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.22% coverage.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  12 scenarios after the documented Compose stack was started and migrated.

## Rollback
Remove `docs/ROLES.md`, remove the Q-12 role-plan cross-reference, and discard
this workflow record; no runtime rollback is needed.

## Completion Artifact
`docs/ROLES.md` contains the approved role contract, concrete security mechanics,
acceptance matrix, and five task-sized implementation steps, while Q-12 points
to it as the authority for subsequent implementation tasks.
