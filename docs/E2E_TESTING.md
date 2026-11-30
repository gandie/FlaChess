# End-to-end testing

The browser suite verifies Fla Chess through its public operator UI with
Python Playwright and Chromium. Unit tests remain the right place for pairing,
ranking, schema, and isolated route details; end-to-end tests cover the user
journeys that connect the browser, API, and database.

## What the suite protects

The suite checks:

- the branded application shell, active navigation, and route changes;
- health and normalized error feedback from the System screen;
- the operator manual and its in-page tie-break chapter links;
- player creation, avatar upload, editing, and deletion;
- tournament creation without setup, metadata editing, and deletion;
- draft registration add/remove behavior, phase and section creation/editing/
  deletion, section assignment, membership editing/withdrawal/re-entry/removal,
  and tie-break configuration/removal;
- automated Swiss preview and confirmation, result entry, standings
  recomputation, section finish, tournament finish, and the public final display;
- manual rounds, manual pairings, game results, participation records, and
  participation edits when pairing automation is unavailable;
- the desktop and narrow-screen visual hierarchy, card ordering, and overflow
  boundary.

Creation tests use unique names and track every player and tournament for
fixture teardown. Cleanup deletes tournaments before players through the
public API and asserts that deletion succeeds. Player and tournament deletion
are API-level checks because those two destructive controls are not currently
exposed in the operator frontend. The suite still requires a real database and
should run against a development instance, not a production deployment.

## Setup

Install the optional browser-test dependencies and Chromium:

```powershell
.\venv\Scripts\python.exe -m pip install -e ".[e2e]"
.\venv\Scripts\python.exe -m playwright install chromium
```

Start a migrated application and PostgreSQL from the repository root:

```powershell
docker compose up --build
docker compose exec app alembic upgrade head
```

If the database already contains data, the UI tests do not require an empty
database. Their generated names avoid collisions with operator records.

## Run and debug

Run the E2E suite from another terminal:

```powershell
.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
```

Run one scenario with Playwright's visible browser and slow-motion inspector:

```powershell
.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium --headed --slowmo 250
```

Use `--tracing on` and the Playwright trace viewer when a failure needs a
browser timeline:

```powershell
.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium --tracing on
.\venv\Scripts\python.exe -m playwright show-trace test-results\<scenario>\trace.zip
```

The exact `test-results` subdirectory is printed by pytest. Traces can contain
application data, so review them before sharing.

The default target is `http://127.0.0.1:8000`. Set `E2E_BASE_URL` for a
different local or CI instance:

```powershell
$env:E2E_BASE_URL = "http://127.0.0.1:8001"
```

## Selector and waiting policy

Prefer selectors in this order:

1. user-visible roles and accessible labels;
2. `data-testid` for stable, meaningful regions that lack an accessible
   selector;
3. a tightly scoped structural selector when the DOM relationship itself is
   part of the behavior.

Do not select by copy when the assertion is about layout, generated class-name
implementation, or an unstable dynamic message. Add a semantic `data-testid`
to the smallest useful region instead.

Wait with Playwright expectations, response events, and locator state. Do not
use `time.sleep`, fixed `page.wait_for_timeout` calls, arbitrary network-idle
states, or other static delays. Browser tests must synchronize on the state
that proves the application reached the expected point. Long workflows may
reload after a persisted edit when the next destructive control is otherwise
hidden by the refreshed disclosure state.

## Visual assertions

Use screenshot baselines only when the pixels themselves are the product. The
baseline suite instead asserts durable visual contracts:

- important regions remain visible;
- desktop cards share a row;
- narrow-screen cards stack without overlap;
- navigation uses the intended responsive arrangement;
- content stays inside the viewport.

These checks catch broken layout and responsiveness without making routine
copy, spacing, palette, or content changes require a new image baseline.

## CI and shared environments

Browser scenarios need a reachable `E2E_BASE_URL`, a migrated PostgreSQL
database, and Chromium installed on the runner. Keep creation data scoped to
the scenario and tracked by the cleanup fixture. Never point this suite at an
environment whose records must be preserved without first reviewing cleanup
and permissions.
