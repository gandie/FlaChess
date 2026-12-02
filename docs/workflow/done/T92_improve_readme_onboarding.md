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

# T92 Improve README Onboarding

## Metadata
- Owner: unassigned
- Created: 2026-12-02
- Updated: 2026-12-02

## Why Needed
The README does not yet explain the current operator login and migration steps
at the point where a new user starts the application, and its visual tour skips
important tournament setup and operation screens.

## Objective
Make the README an accurate, informative, and inviting introduction to the
current application, including setup, operator access, and representative
screenshots.

## Scope
- Verify README claims against current behavior and documentation.
- Improve first-run and operator security guidance.
- Add representative screenshots where feasible.

## Non-Goals
- Change application behavior or introduce deployment policies.
- Rewrite unrelated documentation.

## Target Files
- README.md
- docs/GETTING_STARTED.md
- app/static/sc_tournament_create.png
- app/static/sc_tournament_setup.png
- app/static/sc_pairing_preview.png
- docs/workflow/changelog/2026-12
- docs/workflow/done/T92_improve_readme_onboarding.md

## Verification
- `.\venv\Scripts\python.exe -m unittest discover -s tests -p "test_markdown_boundaries.py"`
  passed after condensing the getting-started guide to its 450-line boundary.
- `.\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests\`
  passed all 242 tests.
- `.\venv\Scripts\python.exe -m coverage report` passed at 88.57%.
- `.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium` passed all
  15 scenarios against the migrated, healthy Compose stack.
- `docker compose exec app alembic current --check-heads` and the Compose
  readiness probe passed.
- Screenshots were captured from the running application with disposable
  example records; fixture cleanup removed those records.

## Rollback
Revert the README, any new screenshots, and this task's workflow records.

## Completion Artifact
The README explains first-run migrations, public and operator access, and
deployment security, and illustrates current tournament creation, setup, and
pairing preview screens. The getting-started guide aligns its first-run
instructions. Existing overview and ceremony images remain illustrative; no
application behavior changed.
