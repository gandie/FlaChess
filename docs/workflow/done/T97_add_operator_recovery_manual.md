# T97 Add Operator Recovery Manual

## Metadata
- Owner: unassigned
- Created: 2026-12-02
- Updated: 2026-12-02

## Why Needed
Local-club operators need a safe, practical reference for recovering from
common tournament-entry mistakes. The current docs explain setup and normal
operation but do not clearly distinguish supported corrections, admin-only
repairs, lifecycle locks, and destructive actions.

## Objective
Document verified recovery journeys for deleting unwanted records, correcting
game results and pairings, and adjusting tournament data through the admin area,
with real screenshots from a representative running stack.

## Scope
- Verify supported corrections in the running UI and SQLAdmin.
- Create an operator recovery manual with safeguards and aftercare.
- Capture representative screenshots from a real journey.
- Link the guide from existing user documentation.

## Non-Goals
- Adding new mutation or recovery capabilities.
- Documenting unsupported direct database edits as routine procedure.
- Automating backups or tournament audit history.

## Target Files
- `docs/OPERATOR_RECOVERY.md`
- `docs/GETTING_STARTED.md`
- `README.md`
- `.dockerignore`
- `app/static/sc_operator_recovery_*.png`
- `tests/test_markdown_boundaries.py`
- `docs/workflow/changelog/2026-12`

## Verification
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed all 286 tests at
  93.58% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed all 15 Chromium
  scenarios after clean migration, head, drift, and readiness checks.

## Rollback
Remove the guide, screenshots, and documentation links, then restore the
previous task and changelog records.

## Completion Artifact
The operator recovery manual now speaks to a first-time tournament operator:
it starts with reassurance and one familiar story, separates normal UI from
Admin correction work, uses the Admin area as a supported recovery wand, and
ends each journey with visible operation/display confirmation. Nine screenshots
from a disposable migrated tournament provide navigation landmarks. Technical
SQL and backup work is reserved for host escalation, and all shared CI stages
pass.
