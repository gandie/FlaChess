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
