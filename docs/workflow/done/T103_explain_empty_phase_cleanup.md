# T103 Explain Empty Phase Cleanup

## Metadata
- Owner: unassigned
- Created: 2026-12-07
- Updated: 2026-12-07

## Why Needed
Deleting a phase's last section currently preserves the empty phase, but the
confirmation and refreshed UI do not explain that relationship. Operators can
mistake the empty phase for an accidental deletion failure and must search
inside phase editing to remove it.

## Objective
Make last-section and empty-phase consequences explicit while preserving the
existing behavior that deleting a section never also deletes its phase.

## Scope
- Warn in the section deletion confirmation when the phase will remain empty.
- Show a clear empty-phase state that explains the phase was retained.
- Offer an explicit direct action to delete an empty phase.
- Keep active and finished tournament structure read-only in the cleanup UI.
- Add focused browser and frontend-contract coverage.

## Non-Goals
- Adding a combined delete-section-and-phase operation.
- Changing database cascade behavior.
- Enabling structural deletion for active or finished tournaments.

## Target Files
- `app/static/structure.js`
- `tests/e2e/test_tournament_setup.py`
- `tests/test_empty_phase_cleanup.py`
- `docs/FEEDBACK.md`
- `docs/workflow/done/T103_explain_empty_phase_cleanup.md`
- `docs/workflow/changelog/2026-12`

## Verification
- Focused tournament setup E2E scenario passed.
- Focused empty-phase frontend contract test passed.
- Markdown boundaries passed with 2 tests.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed strict typing and
  all 290 tests at 93.50% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed migration,
  drift, readiness, and all 15 Chromium scenarios.

## Rollback
Restore the prior generic empty state and deletion confirmation, remove the
direct empty-phase action, and revert focused coverage and task records.

## Completion Artifact
A visible, explicit, tested empty-phase cleanup flow that preserves the phase
after last-section deletion and offers separate empty-phase deletion. The final
section confirmation states the phase consequence, the refreshed phase explains
that it was retained, and the direct **Delete empty phase** action has its own
confirmation. Active and finished tournament cleanup remains read-only.
