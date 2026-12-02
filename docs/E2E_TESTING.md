# End-to-end testing

The browser suite verifies Fla Chess through its operator and public-display UI with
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
operator-authenticated API and asserts that deletion succeeds. Player and
tournament deletion are API-level checks because those two destructive controls
are not currently exposed in the operator frontend. The suite still requires a
real database and should run against a development instance, not a production
deployment.

## Setup

Install the optional browser-test dependencies and Chromium:

```powershell
.\venv\Scripts\python.exe -m pip install -e ".[e2e]"
.\venv\Scripts\python.exe -m playwright install chromium
```

The E2E group is fully pinned in `pyproject.toml`, including its transitive
dependencies. After installation, `pip check` verifies that the pinned browser
test and runtime dependency sets remain compatible.

Start a migrated application and PostgreSQL from the repository root:

```powershell
docker compose up --build
docker compose exec app alembic upgrade head
```

If the database already contains data, the UI tests do not require an empty
database. Their generated names avoid collisions with operator records.

## Run and debug

For fast iteration against an already-running local stack, run pytest directly:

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

For the CI-equivalent completion gate, use
`.\venv\Scripts\python.exe .\tools\run_ci.py e2e`. It provisions and migrates
the isolated stack, runs Chromium through Caddy HTTPS, and tears it down.

## Frontend JavaScript quality

Run the pinned Biome lint and syntax gate through Compose:

```powershell
docker compose run --rm biome
```

The service uses Biome's standalone image, so Node.js, npm, and a package
manifest are not required. It checks every `app/static/*.js` file and treats
warnings as failures. Agents should use
`.\venv\Scripts\python.exe .\tools\run_ci.py frontend` as the completion gate;
the direct Compose command remains useful for rapid frontend checks.

Run the focused frontend browser tests independently when changing API error
handling, routing, or shared rendering helpers:

```powershell
.\venv\Scripts\python.exe -m pytest tests\e2e\test_frontend_modules.py --browser chromium
```

These tests discover and import every static JavaScript module in Chromium,
then directly verify API failure normalization, route matching and stale-route
cancellation, and shared DOM/rendering behavior. They supplement Biome rather
than replacing static linting.

The default target is `https://localhost` through Caddy. The E2E fixtures accept
Caddy's local development certificate while still exercising HTTPS. Set
`E2E_BASE_URL` for a different local or CI instance:

```powershell
$env:E2E_BASE_URL = "http://127.0.0.1:8001"
```

Local E2E fixtures load the repository-root `.env` with existing shell
variables taking precedence. This keeps `OPERATOR_PASSWORD` aligned with a
Compose application that is reading the same file. Browser tests authenticate
through a real browser `fetch`, while helper creation and teardown use a
separate authenticated Playwright API context. Authentication-boundary tests
can therefore enter and leave `PUBLIC` without invalidating setup or cleanup
credentials. Both sessions are verified as `OPERATOR` before a scenario begins.

## Task completion gate

The complete Chromium suite is a mandatory gate for every completed task,
alongside the full unit suite. Run it against a migrated, reachable
development or CI-equivalent stack:

```powershell
.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
```

A task remains active if this suite cannot run or does not pass. Focused
scenarios, unit tests, Docker builds, and static checks are additive evidence,
not substitutes for the full E2E gate. Record the command and result in the task
artifact and changelog entry.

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

### GitHub Actions workflow

The `Tests` workflow runs for pull requests, pushes to `main`, and manual
`workflow_dispatch` runs. In GitHub, open **Actions**, select **Tests**, and
choose **Run workflow** for a manual run. Frontend JavaScript quality, unit
tests, and end-to-end tests are separate jobs and none uses `needs`, so each
failure is isolated from the other jobs.

The unit and E2E jobs use Docker Buildx and the GitHub Actions cache backend.
Docker layer caching preserves the base and Python dependency installation when
`pyproject.toml` and the earlier Dockerfile layers are unchanged. The E2E
image has a separate cache scope for its installed optional dependencies and
Playwright Chromium layer. That puts browser downloads inside a cached image
layer rather than downloading Chromium on every workflow run.

The E2E job builds the `e2e-tests` image once, starts the same image as the
application with PostgreSQL from `docker-compose.yml`, applies Alembic
migrations, and runs pytest through `docker-compose.ci.yml`. It does not
install packages into a separately provisioned application container.

Configure `main` branch protection to require all three workflow checks:

- `Frontend JavaScript quality`
- `Unit tests`
- `End-to-end tests`

The workflow supplies and fails these checks; GitHub branch protection is the
setting that prevents merging while a required check is failing. Keep the
separate cache scopes and jobs unless a demonstrated need requires a redesign.
