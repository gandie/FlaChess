# T104 Add Event-Day Operator Preflight

## Metadata
- Owner: unassigned
- Created: 2026-12-07
- Updated: 2026-12-07

## Why Needed
Operators need a short, visible reminder of avoidable event-day setup risks
before the room gets busy. The feedback identifies attendance, withdrawals,
byes, structure, connectivity, player preparation, and display verification
as useful checks, but they currently live only in planning notes.

## Objective
Add an in-app event-day preflight chapter beside the tie-break manual and link
to it directly from the tournament creation workflow.

## Scope
- Add a calm, operator-focused checklist chapter to the in-app manual.
- Add the chapter to manual navigation and support a direct chapter URL.
- Link the tournament creation card to the preflight chapter.
- Add focused frontend-contract and browser navigation coverage.

## Non-Goals
- Blocking tournament creation or activation from unchecked items.
- Storing acknowledgements or adding operator policy configuration.
- Creating a printable checklist or external guide.

## Target Files
- `app/static/manual.js`
- `app/static/tournaments.js`
- `app/static/app.js`
- `app/static/styles/manual.css`
- `tests/test_event_day_preflight.py`
- `tests/e2e/test_application.py`
- `docs/FEEDBACK.md`
- `docs/workflow/done/T104_add_event_day_preflight.md`
- `docs/workflow/changelog/2026-12`

## Verification
- Focused manual and tournament-creation browser navigation passed.
- Focused manual frontend contract tests passed.
- Markdown boundaries passed with 2 tests.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed strict typing and
  all 291 tests at 93.50% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed migration,
  drift, readiness, and all 15 Chromium scenarios.

## Rollback
Remove the preflight chapter and direct route/link, then restore prior manual
navigation, tests, documentation, and task records.

## Completion Artifact
An event-day preflight chapter available from the manual contents and directly
from tournament creation, with visible navigation verified in Chromium. The
chapter lists eight concrete reminders and links without blocking creation or
storing checklist acknowledgements.
