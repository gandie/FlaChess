# Project Design

## Purpose

Fla Chess is a self-hosted tournament desk for blitz chess. It covers the full
operator path from reusable player records and draft setup through pairings,
results, standings, closeout, and a read-only public display.

## Technology and Runtime Shape

- **Backend:** FastAPI with strict Python typing.
- **Persistence:** PostgreSQL through async SQLAlchemy 2 and Alembic.
- **CRUD:** FastCRUD for generic entity endpoints and SQLAdmin for database
  administration.
- **Frontend:** browser-native HTML, CSS, and JavaScript modules served by
  FastAPI; there is no frontend build step.
- **Local stack:** Docker Compose runs the application and database.
- **Quality gates:** Ruff, mypy, Black, dependency checks, branch coverage,
  Biome, and Chromium end-to-end tests.

`app.main` composes middleware, API and web routers, static assets, and the
database-backed SQLAdmin application. The database-free process can still
serve the public SPA and liveness endpoint, but database-backed startup requires
valid operator security configuration.

## Authority and Invariants

The backend is the authority for lifecycle transitions, relationships, scores,
pairing history, withdrawal state, tie-break configuration, and persisted
standings. Browser behavior improves usability but never replaces route or
domain validation.

Application behavior is organized into explicit boundaries:

- SQLAlchemy models define database shape and constraints.
- Domain modules implement lifecycle, pairing, standing, and membership rules.
- Route modules expose narrow commands and read models.
- Frontend modules call those contracts and render the resulting state.
- Transactions write composed workflow results atomically where partial state
  would be invalid.

Every domain entity uses a generated `BIGINT` primary key. Names and other
business values are not primary keys. See [Data](DATA.md) for the complete
schema and [Automation](AUTOMATION.md) for pairing behavior.

## Tournament Domain

A tournament contains ordered phases, and each phase contains ordered
sections. Players register once per tournament through tournament participants,
then receive section-specific memberships with seed, rating, withdrawal, and
advancement metadata.

The supported phase formats are:

- Swiss;
- single round-robin;
- knockout with one decisive game per generated pairing.

A blitz time control is descriptive tournament metadata. Pairing engines do not
derive round counts or scoring behavior from it.

Tournament and section lifecycles are strict:

`draft -> active -> finished`

Invalid transitions return domain conflicts. Section activation freezes the
ordered tie-break list. Pairing generation operates only on eligible active
sections and blocks when the previous round is incomplete.

Games store nullable White and Black scores until a result is recorded. A
completed score is `0`, `0.5`, or `1`, and the two scores total `1`. Round
participants represent paired, bye, unplayed, and absent outcomes that cannot
be derived safely from a game row alone.

## Access Model

Fla Chess has two server-enforced roles:

| Role | Authority |
| --- | --- |
| `PUBLIC` | Open the SPA, read public data, create reusable players, and inspect health/readiness |
| `OPERATOR` | All PUBLIC actions plus every other API mutation and SQLAdmin |

The operator role comes from one shared password and a signed, HTTP-only,
SameSite Lax session cookie. The cookie lasts 14 days and contains only the
operator role marker. `Secure` is enabled explicitly for HTTPS deployments.

The API mutation middleware is default-deny for `POST`, `PUT`, `PATCH`, and
`DELETE`. The two public exceptions are operator login and player creation.
SQLAdmin reads the same session, so API and administration access cannot drift.

Database-backed startup fails when required operator security configuration is
missing or malformed. Deployment details and rotation guidance live in
[Getting started](GETTING_STARTED.md#public-deployment-security).

## API Shape

Generic entity CRUD and workflow-specific APIs intentionally coexist.

Use generated CRUD for record-oriented create, read, update, and delete
operations when no cross-entity invariant is involved. Use named routes and
services for:

- lifecycle activation and closeout;
- tournament and section workspaces;
- participant registration and section membership;
- round results and participation recovery;
- pairing preview and confirmation;
- standings recomputation;
- operator authentication.

Narrow read routes prevent the browser from reconstructing complex views
through an unbounded chain of generic requests. Narrow commands prevent
partially updated tournament state when several records must change together.

FastAPI validation, domain conflicts, persistence errors, and unexpected
runtime errors are kept distinct. Every response receives a request ID;
unexpected failures are logged with safe correlation metadata without exposing
secrets or tracebacks.

## Frontend

The SPA is a client of the backend contracts, with URL-backed views for:

- tournament catalog and draft creation;
- tournament workspace and player registration;
- draft phases, sections, memberships, seeds, and tie-breaks;
- active-round operation, pairings, participation, results, and standings;
- finished tournament history, displays, podiums, and ceremonies;
- system health, operator session state, and SQLAdmin access.

The frontend follows these constraints:

- use semantic HTML, responsive CSS, and browser-native JavaScript modules;
- centralize API errors, routing, rendering, and pending actions;
- prevent stale navigation work from overwriting the active view;
- preserve operator focus and context during repeated roster operations;
- show loading, empty, validation, conflict, and unavailable states explicitly;
- keep public display and player creation available to `PUBLIC`;
- render operator actions only when appropriate, while relying on the server
  as the authorization boundary.

The public player display refreshes automatically every 30 seconds, can be
paused, and retains manual refresh. Finished displays read preserved final
standings rather than recomputing a historical event.

## Operations

PostgreSQL is the persistence boundary. Production operators own deployment
storage, backups, retention, TLS termination, network isolation, and request
controls outside the application.

`GET /api/health` checks process liveness without requiring the database.
`GET /api/ready` verifies database connectivity and installed Alembic heads.
Compose uses liveness for startup and exposes a separate readiness service for
migrated-runtime checks.

Schema changes require reviewed Alembic migrations. `alembic upgrade head`,
`current --check-heads`, and `check` form the migration verification path.
Database dumps and disposable restore checks are documented in
[Getting started](GETTING_STARTED.md#postgresql-dumps).

## Fla Chess Local Desktop Direction

Fla Chess Local is a possible packaging layer around the existing product, not
a replacement application. Its first target is an installable
operator-only desktop app: the operator runs the tournament from one laptop
without installing Docker, PostgreSQL, or Caddy. The existing Docker,
PostgreSQL, and Caddy deployment remains the server/LAN edition.

### Product boundary

The first accepted boundary is intentionally narrow:

- reuse the current browser frontend;
- run the current FastAPI backend locally;
- store runtime data in an application-owned directory;
- open the operator workspace in a Tauri webview;
- start and stop the backend with the desktop process;
- provide local backups, logs, readiness, and recovery from the app;
- expose no LAN listener by default.

The initial desktop app does not need player-phone registration, public display
networking, offline multi-device synchronization, per-user accounts, automatic
updates, or a Rust backend rewrite. A first release can therefore prove
packaging and operator-local use before adding connectivity policy.

### Recommended architecture

Use Tauri as a thin desktop shell and keep FastAPI as a bundled sidecar:

```text
Tauri application
├─ system webview
│  └─ existing Fla Chess browser frontend
└─ FastAPI sidecar
   ├─ existing domain, route, and persistence code
   └─ local database
      ├─ PostgreSQL during packaging prototype
      └─ SQLite after compatibility is proven
```

Tauri owns operating-system integration: installer, application data paths,
process lifecycle, native file dialogs, window state, logs, and backups. The
sidecar remains the authority for authentication, validation, tournament
domain behavior, and persistence. The frontend continues to use the existing
HTTP contracts.

Do not rewrite the backend in Rust at this stage. That would duplicate the
most mature and tested part of Fla Chess before the desktop packaging problem
has been measured.

### Database forcing line

The PostgreSQL server remains authoritative for the normal deployment. A
desktop prototype may initially bundle or launch a local PostgreSQL process so
that packaging can be validated without changing persistence semantics.

SQLite is the preferred self-contained database only after a compatibility
gate is passed:

- the async SQLite driver is pinned and supported by the startup path;
- all migrations run from an empty SQLite database;
- generated `BIGINT` identity behavior is verified;
- constraints, enum storage, dates, decimals, and cascade behavior match
  PostgreSQL expectations;
- transaction, rollback, and concurrent-session tests pass;
- data can be backed up and restored without copying an open database
  unsafely;
- the shared domain and route suites pass against SQLite, not only a model
  compatibility subset.

These checks should precede any public promise of “self-contained” storage.
SQLite is a later simplification, not a reason to fork domain code.

### Runtime and security decisions

Fla Chess Local should bind its sidecar to loopback by default. The webview and
backend authenticate as a packaged local deployment, but the existing operator
authorization and route validation remain active. Avoid bypassing server
checks merely because both processes are local.

The app must own:

- per-user data, configuration, logs, and backups;
- a random local session secret created on first run;
- a loopback-only port selected without collision;
- startup/readiness feedback and explicit failed-start diagnostics;
- safe shutdown of the sidecar;
- update-compatible migrations before the UI becomes ready.

LAN access is a separate policy gate. Enabling it would expose the local
server to phones and player-display devices, so it must address reachable
addresses, firewall configuration, authentication, certificate trust, request
origin, and accidental network exposure. Do not use `localhost` URLs in the
desktop registration or promotion path when the server is intended to be
reachable from another device.

### Ordered path to Fla Chess Local

1. **Prove the sidecar boundary.**
   Package one operating system's build with Tauri starting a bundled FastAPI
   process, waiting for `/api/ready`, opening the existing frontend, and
   stopping the process cleanly. Keep PostgreSQL external for this proof.
2. **Own runtime state.**
   Move `.env` assumptions into an application data directory and provide
   first-run generation for local secrets, log locations, and database
   configuration.
3. **Add app lifecycle controls.**
   Surface startup, migration, failed readiness, backup, restore, and port
   conflict states in a minimal native shell. Never show a blank webview as a
   success state.
4. **Package PostgreSQL or replace it experimentally.**
   First prove that the desktop installer can run the existing PostgreSQL
   configuration reproducibly. In parallel, create a disposable SQLite test
   profile; do not switch the desktop default yet.
5. **Run the SQLite compatibility gate.**
   Exercise migrations and the shared backend unit/E2E contracts against
   SQLite. Resolve differences in the database layer, not with desktop-only
   forks of domain logic.
6. **Select the self-contained default.**
   Move new desktop installations to SQLite only if the compatibility and
   backup gates pass. Retain PostgreSQL as the server/LAN deployment default.
7. **Add distribution polish.**
   Produce signed or clearly identified installers for supported operating
   systems, document upgrade/rollback, and test startup from a clean user
   profile rather than only a developer machine.
8. **Evaluate LAN as a separate feature.**
   Only after the loopback operator app is stable, design an explicit
   “Enable local network access” flow for player phones and the public display.
   Gate it on network diagnostics and a visible security confirmation.

Each step can stop independently. Step 1 is the first actionable prototype;
steps 2-6 establish a self-contained operator-only app; step 8 is a distinct
networked-product decision.

### Acceptance checks for the first prototype

The first Tauri prototype is successful when:

- one installer creates and starts a local Fla Chess application;
- the webview renders the existing operator UI;
- the backend performs the current readiness and migration path;
- the operator completes one draft, pairing preview, result save, and
  standings recomputation;
- closing and reopening the app preserves data;
- a failed sidecar start produces actionable UI and logs;
- no Python process remains after normal app shutdown;
- the existing server deployment remains unchanged.

## Intentional Policy Boundaries

Fla Chess does not silently choose the following behavior:

- automatic phase advancement or shared tournament-place rules;
- additional tie-break formulas or virtual-opponent policy;
- match-series aggregation, rematches, or automatic knockout tie resolution;
- double round-robin;
- OAuth, SSO, individual accounts, or per-user audit identity;
- multi-operator conflict resolution;
- infrastructure-managed backups, TLS, or edge rate limiting.

Any such feature requires an explicit task, policy decision, tests, and a
corresponding workflow record.
