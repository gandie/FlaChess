# T102 Cache Player Avatars

## Metadata
- Owner: unassigned
- Created: 2026-12-07
- Updated: 2026-12-07

## Why Needed
Player avatars are stored as Base64 data URIs and embedded repeatedly in
player, workspace, operation, standings, and display API payloads. The result
entry measurement showed that even two tiny avatars added 3,888 bytes to one
operation reload, and normal browser HTTP caching cannot reuse embedded data.

## Objective
Replace embedded avatar data in tournament and player JSON responses with
stable content-versioned image URLs and serve those images with safe HTTP
caching while retaining the existing database-backed upload and editing model.

## Scope
- Inventory avatar-bearing player, workspace, operation, standings, and display
  contracts.
- Add a public, versioned player-avatar image endpoint with ETag support.
- Return avatar URLs instead of Base64 image data in non-image JSON responses.
- Add focused route and browser coverage for cache headers, cache validation,
  avatar changes, and avatar rendering.

## Non-Goals
- Moving avatar storage to files or object storage.
- Changing avatar upload formats or server-side normalization behavior.
- Client-side resizing or compression.
- Introducing an offline service worker or asset-cache policy.

## Target Files
- `app/player_avatars.py`
- `app/player_schemas.py`
- `app/player_registration_schemas.py`
- `app/routes/crud.py`
- `app/section_operation_schemas.py`
- `app/tournament_workspace_schemas.py`
- `app/routes/player_registration.py`
- `app/routes/section_operation.py`
- `tests/test_player_registration.py`
- `tests/test_section_operation.py`
- `tests/test_tournament_workspace.py`
- `tests/e2e/test_crud_workflows.py`
- `docs/FEEDBACK.md`
- `docs/workflow/done/T102_cache_player_avatars.md`
- `docs/workflow/changelog/2026-12`

## Verification
- Focused avatar route suite passed 22 tests.
- Focused Chromium avatar and operation journeys passed.
- Markdown boundaries passed with 2 tests.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed strict typing and
  all 289 tests at 93.50% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed migration,
  drift, readiness, and all 15 Chromium scenarios.

## Rollback
Restore Base64 avatar fields in JSON responses and remove the image endpoint,
its cache behavior, and the focused regression coverage.

## Completion Artifact
The feedback document records every player, workspace, operation, standings,
and display avatar source and its new URL-based behavior. Normal JSON responses
contain content-versioned `/api/players/{id}/avatar/{hash}` URLs while the
image endpoint serves bytes with an ETag and one-year immutable caching.
Focused route and browser tests prove 200/304 behavior, stale-version rejection,
avatar replacement, and removal of old image versions.
