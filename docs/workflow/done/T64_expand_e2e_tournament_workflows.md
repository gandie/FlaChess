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

# T64 Expand E2E Tournament Workflows

## Metadata
- Owner: unassigned
- Created: 2026-11-30
- Updated: 2026-11-30

## Why Needed
The existing E2E suite only proves basic loading and record creation. Operators
need browser-level confidence that full player, tournament, structure,
assignment, pairing, game-result, standings, and lifecycle workflows remain
usable as one connected application journey.

## Objective
Expand the Chromium E2E suite to cover complete operator workflows through the
public UI, including player and tournament maintenance and a full minimal
tournament operation circle.

## Scope
- Cover player creation, editing, and deletion through the browser UI.
- Cover tournament creation, editing, minimal setup, activation, and deletion.
- Cover participant assignment, phases, sections, section assignment, pairings,
  game results, standings, and section/tournament completion workflows.
- Add only the stable semantic test hooks needed by those scenarios.
- Document the expanded E2E coverage and validation.

## Non-Goals
- Replace focused unit and route tests.
- Add screenshot baselines or new application behavior.
- Exercise every pairing format in the E2E layer.

## Target Files
- `tests/e2e/`
- `app/static/`
- `docs/E2E_TESTING.md`
- Workflow records

## Verification
- .\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
  - Passed: 8 Chromium scenarios.
- .\venv\Scripts\python.exe -m unittest discover .\tests\
  - Passed: 194 tests.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"
  - Passed: 1 test.
- .\venv\Scripts\python.exe -m unittest discover -s tests -p "test_done_task_evaluation_boundaries.py"
  - Passed before task finalization: 1 test.
- `git diff --check`
  - Passed before task finalization.
- Database cleanup verification
  - Removed all generated records and confirmed no residual `E2E` players or
    tournaments remained before handoff.

## Rollback
Remove the new E2E scenarios, their narrowly scoped test hooks, and the
associated documentation and workflow completion record.

## Completion Artifact
A passing Chromium suite exercises the covered operator workflows end to end,
cleans up unique records, and documents the protected user journeys and exact
validation evidence. Separate scenarios now prove player and tournament CRUD,
minimal and fully configured draft setup, phase/section/membership/tie-break
maintenance, automated and manual round operation, results and standings,
closeout, the public display, manual navigation, and responsive shell behavior.
