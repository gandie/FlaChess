# T107 Generate Tournament Promotion Flyers

## Metadata
- Owner: unassigned
- Created: 2026-12-07
- Updated: 2026-12-07

## Why Needed
The first tournament had lower attendance than expected. Operators can reduce
promotion friction if a draft tournament can immediately produce a branded
shareable image without moving event details into an external design tool.

## Objective
Add a simple in-app PNG flyer generator for draft tournaments, using the
existing Fla Chess visual language and a one-off venue/contact line that is not
persisted in the tournament model.

## Scope
- Add a public-display QR endpoint for a specific tournament.
- Add a flyer generator card to draft tournament overview screens.
- Render a 1080x1350 PNG in the browser from tournament metadata, formats,
  venue/contact text, and the display URL/QR.
- Preview the flyer and download it with a tournament-specific filename.
- Add focused route, frontend-contract, and browser download coverage.

## Non-Goals
- Persisting venue, organizer, registration, or marketing fields on tournaments.
- Scheduling or publishing flyers to social platforms.
- PDF, print layout, template selection, or multi-language support.

## Target Files
- `app/routes/tournament_catalog.py`
- `app/static/promotion.js`
- `app/static/tournaments.js`
- `app/static/styles/tournament.css`
- `tests/test_tournament_catalog.py`
- `tests/test_tournament_flyer.py`
- `tests/e2e/test_crud_workflows.py`
- `docs/workflow/done/T107_generate_tournament_flyers.md`
- `docs/workflow/changelog/2026-12`

## Verification
- Focused QR route, canvas contract, and PNG download tests passed.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed strict typing and
  all 296 tests at 93.54% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed migration,
  drift, readiness, and all 15 Chromium scenarios.

## Rollback
Remove the flyer UI and tournament QR endpoint, restore the prior tournament
overview, and revert focused tests and bookkeeping records.

## Completion Artifact
A draft tournament operator can add one-off venue/contact text, preview a
branded promotion flyer, and download a valid PNG containing event details and
a QR to the public display without changing persisted tournament data. The
E2E journey verifies the downloaded PNG is exactly 1080x1350, the QR endpoint
uses the current host and event-specific display route, and the promotional line
remains browser-only.
