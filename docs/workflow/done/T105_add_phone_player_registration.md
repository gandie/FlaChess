# T105 Add Phone Player Registration

## Metadata
- Owner: unassigned
- Created: 2026-12-07
- Updated: 2026-12-07

## Why Needed
Player creation is public, so players can use their own phones for names and
avatars. The first tournament confirmed that a shared QR code helped, but
operators currently need an external generator and the avatar form does not
clearly explain that Fla Chess does not discover photos on the operator laptop.

## Objective
Add an internal QR-code registration flow that points phones at the public
Players screen, with a readable URL fallback and clearer avatar onboarding.

## Scope
- Generate a QR image inside Fla Chess from the current request origin.
- Show an operator-only QR registration card on the Players screen.
- Keep the phone destination and network requirement visible.
- Add contextual player-registration links to tournament creation.
- Clarify upload and initials fallback copy near avatar selection.
- Add focused API and browser coverage.

## Non-Goals
- Sending invitations or verifying player identity.
- Webcam capture or dedicated registration stations.
- Scanning local photos or inferring identities.
- Supporting an operator laptop address that phones cannot reach.

## Target Files
- `pyproject.toml`
- `app/routes/player_registration.py`
- `app/static/players.js`
- `app/static/tournaments.js`
- `app/static/styles/tournament.css`
- `tests/test_player_registration.py`
- `tests/test_player_phone_registration.py`
- `tests/e2e/test_crud_workflows.py`
- `docs/FEEDBACK.md`
- `docs/workflow/done/T105_add_phone_player_registration.md`
- `docs/workflow/changelog/2026-12`

## Verification
- Focused QR route and player browser tests passed.
- Markdown boundaries passed with 2 tests.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed strict typing and
  all 293 tests at 93.52% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed migration,
  drift, readiness, and all 15 Chromium scenarios.

## Rollback
Remove the QR dependency and endpoint, restore the prior Players and tournament
creation screens, and revert the focused coverage and task records.

## Completion Artifact
An operator-visible QR code generated in-process, a readable phone URL,
verified image decoding/headers, clearer avatar guidance, and browser evidence
that player registration remains available from the shared link. The Players
screen provides the QR, a copyable link, and a downloadable PNG; tournament
creation links to the same player-registration path. Avatar upload copy states
that Fla Chess does not discover photos and that initials remain the fallback.
