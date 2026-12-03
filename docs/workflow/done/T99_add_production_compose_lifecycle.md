# T99 Add Production Compose Lifecycle

## Metadata
- Owner: unassigned
- Created: 2026-12-03
- Updated: 2026-12-03

## Why Needed
The development Compose stack must not restart containers after a host reboot,
while a production deployment needs Docker to restore the long-running
application, reverse proxy, and database services.

## Objective
Add an explicit production Compose override and document a reproducible
production startup command.

## Scope
- Add production restart policies through a separate Compose file.
- Keep the base Compose stack free of automatic restart policies.
- Document development and production startup commands.
- Add focused deployment configuration coverage.

## Non-Goals
- Add a systemd unit.
- Change application or database runtime behavior.
- Define backups, monitoring, or host firewall policy.

## Target Files
- `docker-compose.yml`
- `docker-compose.prod.yml`
- `Dockerfile`
- `README.md`
- `tests/test_deployment.py`
- `docs/workflow/changelog/2026-12`

## Verification
- `docker compose -f .\docker-compose.yml -f .\docker-compose.prod.yml config
  --quiet` passed.
- Focused deployment tests passed 6 tests.
- Markdown boundary tests passed 2 tests.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome across
  12 files.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed 287 tests at
  93.58% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed all 15 Chromium
  scenarios after migration, drift, and readiness checks.

## Rollback
Remove the production override and production startup documentation, then
restore the previous base Compose restart configuration.

## Completion Artifact
The merged production Compose configuration uses `unless-stopped` for the
three long-running services, development remains non-restarting, startup is
documented, and all required validation passes. The production override is also
available inside the unit-test image so its lifecycle policy remains covered.
