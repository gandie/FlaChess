# T108 Design Fla Chess Local

## Metadata
- Owner: unassigned
- Created: 2026-12-07
- Updated: 2026-12-07

## Why Needed
Fla Chess currently depends on Docker, PostgreSQL, Caddy, and a shared-server
deployment. A packaged local operator application could make installation
calmer for clubs and schools, but the desktop shell, database choice, LAN
scope, packaging, and security consequences need an explicit design before
implementation starts.

## Objective
Document a forcing-line architecture and actionable prototype sequence for
Fla Chess Local: an operator-only desktop application that reuses the existing
web product while keeping the server deployment intact.

## Scope
- Define the first Fla Chess Local product boundary.
- Describe the recommended Tauri sidecar architecture.
- Compare PostgreSQL and SQLite phases without committing prematurely.
- Record LAN/display/public networking as a later gate.
- Define ordered implementation steps and stop/go checks.

## Non-Goals
- Implementing Tauri or SQLite.
- Rewriting the backend in Rust.
- Promising offline synchronization, mobile binaries, or managed hosting.
- Replacing the Docker/PostgreSQL deployment.

## Target Files
- `docs/DESIGN.md`
- `docs/workflow/done/T108_design_local_desktop_app.md`
- `docs/workflow/changelog/2026-12`

## Verification
- Markdown boundaries passed with 2 tests.
- `.\venv\Scripts\python.exe .\tools\run_ci.py frontend` passed Biome.
- `.\venv\Scripts\python.exe .\tools\run_ci.py unit` passed strict typing and
  all 296 tests at 93.54% branch coverage.
- `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` passed migration,
  drift, readiness, and all 15 Chromium scenarios.

## Rollback
Remove the Fla Chess Local design chapter and restore the task and changelog
records.

## Completion Artifact
A reviewable architecture chapter with explicit non-goals, decision gates, and
actionable steps from a Tauri prototype to a possible self-contained SQLite
desktop app. The chapter keeps PostgreSQL as the server default, requires a
full SQLite compatibility gate, binds the first prototype to loopback, and
defers LAN access as a separate security feature.
