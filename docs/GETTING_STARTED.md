# Getting started

This guide covers local setup, database development, and operator/API surfaces.
See the [README](../README.md) or [Troubleshooting](TROUBLESHOOTING.md).

## Run with Docker

If `.env` does not exist, copy the example and start from the repository root:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

In another terminal, run `docker compose exec app alembic upgrade head`
before using database-backed features.

Open:

- [Application](https://localhost)
- [Process liveness](https://localhost/api/health)
- [Database readiness](https://localhost/api/ready)
- [Interactive API documentation](https://localhost/docs)
- [SQLAdmin](https://localhost/admin)

Caddy alone publishes `80` and `443` to FastAPI over the internal network while persisting certificate data.
The default `CADDY_SITE_ADDRESS=localhost` uses a local certificate that browsers require users to trust.
For public HTTPS, set `CADDY_SITE_ADDRESS` to the DNS hostname without a URL scheme after DNS and ports `80`/`443` are ready.

PostgreSQL is published on port `5432`. Compose reads `DATABASE_URL` and the
PostgreSQL initialization settings from `.env`, which is ignored by Git. The
checked-in `.env.example` uses development-only database and operator
credentials. Configure these settings before starting a database-backed application:

- `OPERATOR_PASSWORD` is the one shared operator login password.
- `OPERATOR_SESSION_SECRET` signs the operator session cookie and must contain
  at least 32 characters.
- `CADDY_SITE_ADDRESS` is the local or public hostname Caddy serves. It defaults
  to `localhost`.
- `OPERATOR_SESSION_SECURE_COOKIE` is `true` for the Compose HTTPS stack. Set it
  to `false` only for explicit host-run HTTP development.
- `PLAYER_CREATION_RATE_LIMIT` and `PLAYER_CREATION_RATE_WINDOW_SECONDS` default to `5` requests per client in `60` seconds. State is process-local and resets on restart; use an edge limiter for deployment-wide enforcement.

Startup fails when a database-backed application has missing or malformed
operator settings. Replace every development-only value before any shared or
public deployment, and do not reuse the operator password as the session
signing secret.

### Public deployment security

Before exposing Fla Chess beyond a physically protected development machine:

1. Supply `OPERATOR_PASSWORD` from a secret manager or protected deployment
   environment. Use a long, unique password and never commit it.
2. Generate `OPERATOR_SESSION_SECRET` independently with at least 32
   high-entropy characters. Use a secret manager; do not derive it from the
   operator password.
3. Let the Caddy service terminate HTTPS, or use another trusted reverse proxy or
   ingress, restrict direct access to the application port, and set
   `OPERATOR_SESSION_SECURE_COOKIE=true`. Keep `Secure` disabled only for
   explicit local HTTP development.
4. Preserve the `Host` and `X-Forwarded-Proto` behavior expected by the trusted
   proxy, and verify a real public request receives a cookie containing
   `Secure`, `HttpOnly`, and `SameSite=Lax`.
5. Limit access to the deployment environment and PostgreSQL. Caddy provides
   TLS termination in the default stack, but firewall policy, DNS, backups,
   monitoring, and additional edge controls remain deployment responsibilities.

To rotate the operator password, replace `OPERATOR_PASSWORD` and restart the
application. Existing sessions remain valid because the cookie contains a role
marker, not a password. To revoke every current session while rotating, replace
`OPERATOR_SESSION_SECRET` and restart as well; signed cookies from the previous
secret become invalid immediately. Rotate both values if credential exposure is
suspected.

Keep `DATABASE_URL` consistent with `POSTGRES_DB`, `POSTGRES_USER`, and
`POSTGRES_PASSWORD`. URL-encode a password that contains characters reserved
in a URL.

## Run on the host

Install the project, application dependencies, and development quality tools
into the existing virtual environment:

```powershell
.\venv\Scripts\python.exe -m pip install -e ".[dev]"
```

`pyproject.toml` is the only dependency source. Every direct and transitive
Python package is pinned, so a clean install reproduces the reviewed
environment:

```powershell
.\venv\Scripts\python.exe -m pip install -e ".[dev]"
.\venv\Scripts\python.exe -m pip check
```

To update dependencies, change their exact pins in `pyproject.toml`, run
`pip check`, and pass the full unit and E2E gates. Docker dependency layers are
reused for source-only changes.
Run the complete CI-equivalent workflow with `.\venv\Scripts\python.exe .\tools\run_ci.py`;
append `frontend`, `unit`, or `e2e` for one isolated CI stage.

FastAPI and Alembic automatically load the project-root `.env`. Values already
set in the shell or container take precedence. For host-run commands, use
`127.0.0.1` instead of the Compose hostname `postgres`:

```powershell
$env:DATABASE_URL = "postgresql+asyncpg://fla_chess:fla_chess@127.0.0.1:5432/fla_chess"
$env:OPERATOR_PASSWORD = "<long unique password>"
$env:OPERATOR_SESSION_SECRET = "<at least 32 high-entropy characters>"
$env:OPERATOR_SESSION_SECURE_COOKIE = "false"
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The application checks PostgreSQL during startup. If `DATABASE_URL` is unset or
the database cannot be reached, it logs a warning and continues to serve
routes that do not use the database.

`GET /api/health` is a process-liveness check and deliberately does not require
the database. `GET /api/ready` is the deployment readiness check: it returns
`200` only after a database query succeeds and the installed `alembic_version`
revisions match the migration script heads. It returns `503` with `database` or
`migrations` status details when configuration, connectivity, or migration
state is not usable.

## Operator session foundation

The shared operator credential is managed through:

- `POST /api/auth/login` with `{"password": "..."}`;
- `GET /api/auth/session` for the current `PUBLIC` or `OPERATOR` role;
- `POST /api/auth/logout` to clear an authenticated session.

Successful login creates a signed, HTTP-only, SameSite Lax cookie. The session
cookie stores only the operator role marker, expires after 14 days, and has the
Secure attribute when `OPERATOR_SESSION_SECURE_COOKIE=true`. Rotating the
session secret invalidates existing sessions. Verification permits up to five
seconds of positive clock skew so a just-issued cookie is not invalidated by a
small clock correction; expired tokens and larger future timestamps remain
invalid.

Open the System page to see the current `PUBLIC` or `OPERATOR` role. PUBLIC
visitors can enter the shared password there; OPERATOR users can sign out or
open SQLAdmin. Operator passwords are never stored in browser local storage.

Every `POST`, `PUT`, `PATCH`, or `DELETE` under `/api` now requires an operator
session except `POST /api/auth/login` and `POST /api/players`. Public reads and
player creation remain available. SQLAdmin uses the same operator session.

| Capability | PUBLIC | OPERATOR |
| --- | --- | --- |
| Read application data and open the SPA, API docs, health, and readiness | Yes | Yes |
| Create a reusable player | Yes | Yes |
| Update or delete a player | No | Yes |
| Mutate any other domain data | No | Yes |
| Open and mutate SQLAdmin | No | Yes |

This is a server-enforced contract. New API mutations are operator-only unless
the public-mutation allowlist is deliberately changed and covered by route
matrix tests. Frontend controls reflect the role but are not the security
boundary.

## First tournament

1. Open the tournament catalog.
2. Create a draft tournament and add reusable player records.
3. Register at least two participants and define phases, sections, rounds, and
   tie-breaks.
4. Activate the tournament, then activate an eligible section.
5. Preview and confirm pairings, or create a round manually.
6. Record results and review the recomputed standings.
7. Finish each section and then the tournament to preserve the final tables.

The setup view keeps player lists, seed suggestions, activation readiness, and
unsupported tie-break codes visible. Active and finished rosters are read-only.

### Operator workspace

- The tournament desk opens on the newest active or draft tournament.
- URL-backed views retain the current screen across refresh and browser
  navigation.
- Tournament setup preserves scroll position, open disclosures, unrelated form
  values, and keyboard focus during repeated roster actions.
- Draft section rosters collapse behind an assigned-player count.
- Player records can include a PNG, JPEG, or WebP avatar up to 5 MB. The
  server center-crops it to 200×200, converts it to PNG, and stores the
  resulting Base64 data URI with the player.
- Active operation places the current round, incomplete results, and standings
  ahead of less common controls.
- Pairing preview shows named players, colors, byes, awarded scores, warnings,
  seed order, target round, and format policy.
- Confirming a plan reloads and revalidates the expected round before creating
  it transactionally.
- Finished tournament views switch to read-only history and preserved podiums.

### Player display

Open a tournament display at:

```text
/#/display/tournaments/{id}
```

It shows the current phase, the latest round's pairings and results, round
participation notes, and standings by default. Earlier rounds remain available.
Finished tournaments use a victory-ceremony view backed by final snapshots.
Player names are paired with avatars in rosters, games, standings, podiums, and
the final ceremony; initials are used when no avatar has been uploaded.

## API routes

With `DATABASE_URL` configured, CRUD is available under:

- `/api/players`
- `/api/tournaments`
- `/api/tournament-participants`

### Tournament lifecycle

Tournaments start in `draft`. Register at least two participants, then use:

- `POST /api/tournaments/{id}/activate`
- `POST /api/tournaments/{id}/finish`
- `POST /api/tournament-sections/{id}/activate`
- `POST /api/tournament-sections/{id}/finish`

Invalid lifecycle transitions return `409`.

### Operator read and write contracts

- `GET /api/tournament-summaries` returns lifecycle and participant, phase, and
  section counts without a paginated CRUD envelope.
- `GET /api/player-summaries` supplies operator player records.
- `/api/tournaments/{id}/participants` supports scoped participant reads,
  creation, and deletion. Writes reject non-draft tournaments.
- `GET /api/tournaments/{id}/workspace` returns participants, nested phases and
  sections, section memberships and ratings, tie-break configuration, supported
  codes, activation readiness, and advancement metadata.
- `GET /api/tournament-sections/{id}/operation` returns members, rounds, games,
  participation, lifecycle state, and active tie-break metadata.
- `GET /api/tournament-sections/{id}/pairing/preview` plans the next round.
- `POST /api/tournament-sections/{id}/pairing/confirm` commits the returned
  `expected_round_number` transactionally. A `409` means the plan became stale
  or could not be committed; no partial round is retained.
- `GET /api/tournament-sections/{id}/standings?through_round_id={round_id}`
  reads standings snapshots.
- `POST /api/tournament-sections/{id}/standings/recompute?through_round_id={round_id}`
  recomputes the selected round's snapshot.

Manual round, pairing, and participation APIs remain available as recovery
controls without bypassing the standard operation view.

## SQLAdmin

SQLAdmin is mounted at `/admin` and registers all 12 persisted domain models.
Views provide list, detail, search, and supported form operations for players,
tournament structure, memberships, rounds, participation, games, tie-breaks,
and standing snapshots. Lifecycle fields are excluded where transitions must
remain route-controlled.

SQLAdmin uses the same signed operator cookie as the API. Anonymous page and
direct mutation requests redirect to `/admin/login`. The SQLAdmin login form
accepts the configured operator password; its username field is not an account
identity. Logging out from SQLAdmin clears the same session used by the API.

For supported corrections and deletion precautions, use the
[operator recovery guide](OPERATOR_RECOVERY.md). It covers result correction,
pairing repair, unwanted-record deletion, standings recomputation, and stop
conditions for dependent rounds.

## Database development

Run SQL against the PostgreSQL service with the PowerShell helper. The service
must already be running through `docker compose up`.

```powershell
.\tools\psql.ps1 -Query "SELECT id, name FROM player;"
```

The helper also accepts a SQL file:

```powershell
# Add 24 randomized player names and three draft tournaments.
.\tools\psql.ps1 -File .\tools\seed_database.sql

# Remove tournament and player data, including dependent rows and identities.
.\tools\psql.ps1 -File .\tools\cleanup_database.sql
```

Run cleanup before reseeding when a completely fresh dataset is required.
Cleanup uses `TRUNCATE ... RESTART IDENTITY CASCADE`, removing all
tournament-owned records through database foreign keys and resetting generated
IDs.

The helper uses the `.env.example` development values (`fla_chess` for
`POSTGRES_USER` and `POSTGRES_DB`). Update its `-U` and `-d` values when those
settings change. It stops on SQL errors and passes an inline query as one
argument to `psql -c`, or streams a selected SQL file through standard input.

## PostgreSQL dumps

With the PostgreSQL Compose service running, export a plain SQL dump through the
repository helper:

```powershell
.\tools\database_dump.ps1 -Export .\backups\fla_chess.sql
```

Import a dump into an empty `fla_chess` database:

```powershell
.\tools\database_dump.ps1 -Import .\backups\fla_chess.sql
```

The helper creates the export directory when needed, omits ownership and
privilege statements for portability, and stops imports on the first SQL error.
Use the same `.env.example` development credentials as `psql.ps1`; update the
`-U` and `-d` values in both helpers when the Compose database settings change.

The equivalent direct commands are:

```powershell
docker compose exec -T postgres pg_dump -U fla_chess -d fla_chess `
  --format=plain --no-owner --no-privileges |
  Set-Content -LiteralPath .\backups\fla_chess.sql -Encoding utf8

Get-Content -LiteralPath .\backups\fla_chess.sql -Raw |
  docker compose exec -T postgres psql -U fla_chess -d fla_chess `
  -v ON_ERROR_STOP=1
```

Treat dumps as sensitive application data: keep them out of version control,
restrict access, choose storage and retention appropriate to the deployment,
and periodically verify a restore into a disposable empty database. These
commands are operator tools and examples only; they do not schedule backups,
replicate them, enforce retention, or define recovery ownership.

## Database migrations

Fla Chess uses an async Alembic environment configured through `DATABASE_URL`
and the application's declarative metadata.

From a running Compose stack:

```powershell
docker compose exec app alembic upgrade head
docker compose exec app alembic current --check-heads
docker compose exec app alembic check
```

Upgrade the database before comparing metadata. `current --check-heads` fails
when the installed revision is not one of the configured migration heads;
`check` fails when the database at `head` would require new autogenerate
operations to match SQLAlchemy metadata. CI resets its PostgreSQL volume, then
runs all three commands before starting readiness and browser checks.

Compose keeps its application health check on process liveness so startup can
be completed before an initial migration. After applying migrations, run the
separate database readiness probe:

```powershell
docker compose run --rm --no-deps readiness
```

Generate a migration after changing models:

```powershell
docker compose exec app alembic revision --autogenerate -m "add tournament model"
```

Review every generated operation before committing the revision. Do not
hand-edit the database to hide schema differences. A model change must either
be reflected by a reviewed migration or be reverted so `alembic check` stays
clean. Destructive schema changes require an explicit operator-approved
rollback and data-migration plan; this workflow does not test downgrades.

For host-run Alembic commands, set `DATABASE_URL` to use `127.0.0.1`. The
`postgres` hostname in `.env.example` is only resolvable inside the Compose
network.

## Tests

Run the complete CI-equivalent workflow:

```powershell
.\venv\Scripts\python.exe .\tools\run_ci.py
```

This command uses the same stage implementation as GitHub Actions and runs the
stages in fail-fast order. Use one stage during development when only that
surface changed:

| Command suffix | Stage behavior |
| --- | --- |
| `frontend` | Runs pinned Biome over `app/static`, treating warnings as failures |
| `unit` | Builds the unit image, runs mypy, then all unit boundaries and coverage |
| `e2e` | Builds the browser image; resets PostgreSQL; runs migrations, head and drift checks, readiness, and all Chromium scenarios through Caddy HTTPS; always tears down |

The implementation lives in [`tools/run_ci.py`](../tools/run_ci.py). GitHub
Actions selects the same three stages in
[`.github/workflows/tests.yml`](../.github/workflows/tests.yml).

For fast unit iteration, direct mypy, Ruff, Black, unittest, and coverage
commands are allowed, but they skip the CI image and are not completion
evidence. `unit` is the required gate.

The initial 2026-11-30 baseline is 87.97% across 2,722 application statements
and 570 branches. The checked floor is 87.00%; the report includes per-file
branch coverage so pairing, standings, and route regressions remain visible.

These direct commands are development shortcuts, not completion evidence.
Use `.\venv\Scripts\python.exe .\tools\run_ci.py unit` for the CI-equivalent
unit gate.

### End-to-end browser tests

For fast direct E2E work, install `.[e2e]` and Playwright Chromium, then start
the local stack:

```powershell
docker compose up --build
```

Run pytest against that already-running stack:

```powershell
.\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium
```

Use `.\venv\Scripts\python.exe .\tools\run_ci.py e2e` for completion evidence:
it provisions the migrated, clean CI-equivalent stack instead of relying on an
existing local application. Targeted commands never replace the shared stages.

Tests use `https://localhost` by default and accept Caddy's local certificate.
Set `E2E_BASE_URL` to target a different running Fla Chess instance:

```powershell
$env:E2E_BASE_URL = "http://127.0.0.1:8001"
```

The suite creates and removes uniquely named development records. See
[End-to-end testing](E2E_TESTING.md) for covered journeys, stable selector
rules, automatic-waiting requirements, tracing, and responsive visual checks.

Related implementation notes live in [Design](DESIGN.md), [Data](DATA.md),
[Automation](AUTOMATION.md), and [Tie-breaks](TIE_BREAKS.md).
