# T109 Refine Tournament Flyer Design

## Metadata
- Owner: unassigned
- Created: 2026-12-07
- Updated: 2026-12-07

## Why Needed
The first generated flyer lacks a strong chess-specific visual thesis, includes
phase labels without enough context, and always embeds a public-display QR
that may become stale when an event is not publicly hosted.

## Objective
Redesign the flyer around Fla Chess's established chessboard, knight, typography,
and brass/charcoal visual language while allowing the operator to omit QR
integration entirely.

## Scope
- Remove phase information from flyer content.
- Add an operator-controlled public-display QR toggle.
- Redesign the 1080x1350 composition with board-grid and knight-move motifs.
- Give the no-QR variant a complete standalone lower composition.
- Add focused frontend and browser-download coverage for both QR states.

## Non-Goals
- Persisting flyer-specific preferences.
- Adding template, language, or print/PDF selection.
- Changing tournament display hosting behavior.

## Target Files
- `app/static/promotion.js`
- `app/static/tournaments.js`
- `app/static/styles/tournament.css`
- `tests/test_tournament_flyer.py`
- `tests/e2e/test_crud_workflows.py`
- `docs/workflow/done/T109_refine_tournament_flyer_design.md`
- `docs/workflow/changelog/2026-12`

## Verification
- Focused flyer contract and PNG download tests passed with QR enabled and
  disabled, including 1080x1350 image assertions.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed strict typing and
  all 296 tests at 93.54% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed migration,
  drift, readiness, and all 15 Chromium scenarios.

## Rollback
Restore the prior flyer composition, remove the QR toggle, and revert focused
coverage and task records.

## Completion Artifact
A verified 1080x1350 flyer with no phase labels, a clear optional-QR control,
and a distinctive chessboard/brand-mark visual identity in both QR and no-QR
variants. The QR version has a bounded public-display plate; the no-QR version
replaces that space with a complete “Take your place at the board / Your move”
closing composition. Follow-up visual review removed the platform-dependent
Unicode knight and disconnected move stroke; the final motif uses the existing
Fla Chess page grammar directly: a left checkerboard rail and right brass
perforation rail with the event information in the clear center field.
Rendered QR and no-QR canvases were visually reviewed after the corrections,
including the long-URL footer; the URL now breaks within its plate instead of
clipping.
