# Fla Chess Software Quality Audit

Last reviewed: 2026-11-30

## Purpose

This document is the controlled source for quality-improvement planning. It
records the current baseline and turns each gap into an independently actionable
work item. It is not a backlog or task lifecycle file. When a recommendation is
selected, create one normal task file under `docs/workflow/tasks/`.

## Overall Assessment

Fla Chess has strong domain modeling, transactional pairing, useful unit and
browser coverage, focused architecture boundaries, Black enforcement, and
unusually complete documentation.

| Deployment context | Score |
| --- | ---: |
| Single-operator local application | 8/10 |
| Production-deployable system | 6/10 |

| Quality area | Score | Summary |
| --- | ---: | --- |
| Domain correctness | 9/10 | Clear rules and focused tests |
| Automated testing | 8.5/10 | Strong unit and E2E breadth |
| Architecture and maintainability | 8/10 | Modular pairing and route boundaries |
| Documentation and workflow | 9/10 | Explicit design, task, and validation records |
| CI enforcement | 5/10 | Good jobs, but workflow is manual-only |
| Dependency reproducibility | 6/10 | Minimum versions without a lock |
| Operations and observability | 5/10 | Basic health and logging only |
| Network security | 4/10 | Intentionally unauthenticated local service |

## Current Strengths

- Pairing engines are separated by format and share validated domain types.
- Pairing generation uses transactions and locks the section during generation.
- Unit, boundary, container, and Chromium E2E tests cover major operator paths.
- Black checks both application and test code from the unit boundary suite.
- File and function size boundaries prevent excessive concentration.
- Database models, constraints, migrations, and route contracts are documented.
- Browser tests reject uncaught page errors and clean up generated records.
- Documentation explicitly states the single-operator security assumption.

## Actionable Improvement Catalog

Use the stable IDs below when discussing or assigning work. Implement only the
selected ID and its stated dependencies in a task.

### Q-01 Require Quality Gates on Pull Requests

- **Priority:** P0
- **Status:** Completed by T69
- **Why:** The workflow previously used only `workflow_dispatch`, allowing
  changes to merge without running the existing unit and E2E gates.
- **Scope:** Trigger the workflow for pull requests and protected-branch pushes;
  keep manual dispatch; document required check names.
- **Acceptance criteria:** Unit and E2E jobs run automatically on every pull
  request; failed jobs block the configured merge path; manual dispatch remains.
- **Non-goals:** Release automation, deployment, or application behavior.
- **Dependencies:** None.
- **Likely files:** `.github/workflows/tests.yml`, docs.
- **Verification:** Workflow syntax validation, unit-test job, full E2E job.
- **Outcome:** Pull requests, `main` pushes, and manual dispatch run `Unit tests`
  and `End-to-end tests`; branch protection must require both check names.

### Q-02 Add Ruff as a Correctness and Import Gate

- **Priority:** P0
- **Status:** Completed by T70
- **Why:** Black formats code but does not detect unused imports, late imports,
  common defects, or unsafe patterns.
- **Scope:** Add Ruff as a development dependency, choose a focused ruleset,
  fix current findings, and enforce it in boundary tests and Docker unit tests.
- **Acceptance criteria:** `ruff check app tests` passes from local and container
  environments; new violations fail the full unit gate.
- **Non-goals:** Custom formatting rules or replacement of Black.
- **Dependencies:** None.
- **Likely files:** `pyproject.toml`, `Dockerfile`, test boundary code.
- **Verification:** Ruff check, Black check, full unit suite, full E2E suite.
- **Outcome:** Ruff checks application and test code with focused Bugbear,
  import, syntax, and Pyflakes rules from the unit boundary suite and the
  development-installed Docker unit-test target.

### Q-03 Lock Python and Quality Dependencies

- **Priority:** P0
- **Status:** Completed by T71
- **Why:** Open lower bounds in `pyproject.toml` allow CI, Docker, and hosts to
  resolve different transitive versions over time.
- **Scope:** Use exact pins in `pyproject.toml` as the reviewed lock surface and
  reuse those pins in Docker and CI installs.
- **Acceptance criteria:** A documented command reproduces the dependency set;
  CI and Docker use the locked set; package compatibility passes.
- **Non-goals:** Automatic dependency upgrades or runtime dependency redesign.
- **Dependencies:** None.
- **Files:** `pyproject.toml`, `Dockerfile`, setup docs, boundary tests.
- **Verification:** Exact-pin boundary, `pip check`, cached Docker dependency
  stages, full unit suite, and full E2E suite.
- **Outcome:** Runtime, development, and E2E dependency closures are pinned in
  `pyproject.toml`; hosts, Docker, and CI consume the same definitions; Docker
  dependency layers are established before application-source copies.

### Q-04 Add Static Type Checking

- **Priority:** P1
- **Status:** Completed by T72
- **Why:** Domain and database code rely on structured types, but no type
  checker catches contract drift or invalid nullable assumptions.
- **Scope:** Choose Pyright or mypy; type-check application code first; define a
  strict baseline; integrate the check into CI and unit boundaries.
- **Acceptance criteria:** The selected checker passes; new errors fail quality
  gates; unresolved external-library gaps are explicit and narrowly scoped.
- **Non-goals:** Typing every test or introducing broad `Any` casts.
- **Dependencies:** Q-02.
- **Likely files:** `pyproject.toml`, checker config, `app/`, Docker, CI.
- **Verification:** Type check, unit suite, E2E suite.
- **Outcome:** Mypy 2.4.1 runs in strict mode for all application modules,
  catches 65 files of local contract drift through the unit boundary suite, and
  runs explicitly in the Docker-based CI unit job. The initial baseline has no
  broad `Any` casts or external-library suppressions.

### Q-05 Establish Coverage Baselines

- **Priority:** P1
- **Status:** Completed by T73
- **Why:** Test count is known, but untested branches and meaningful coverage
  regressions are invisible.
- **Scope:** Add coverage tooling, collect application coverage for the unit
  suite, document the baseline, and fail on regression or an agreed floor.
- **Acceptance criteria:** Coverage runs in local and container gates; branch
  coverage is reported for domain-critical modules; a checked threshold exists.
- **Non-goals:** Chasing 100% coverage or counting frontend E2E as Python unit
  coverage.
- **Dependencies:** Q-02; Q-04 is independent.
- **Likely files:** `pyproject.toml`, Docker, CI, `.gitignore`, tests/docs.
- **Verification:** Coverage command, threshold gate, full unit and E2E suites.
- **Outcome:** Coverage 7.18.0 measures the unit suite with branch analysis
  over `app/`. The 2026-11-30 baseline is 87.97% across 2,722 statements and
  570 branches, with an 87.00% configured floor. Local reports, the Docker
  unit target, and CI show per-file branch coverage and fail below the floor.

### Q-06 Gate Frontend JavaScript Quality

- **Priority:** P1
- **Status:** Completed by T74
- **Why:** Eleven JavaScript modules currently lack lint, syntax, and focused
  unit validation beyond browser flows and static string assertions.
- **Scope:** Select ESLint or Biome, configure browser ESM rules, fix existing
  findings, and add focused tests for `api.js`, router, and shared rendering
  behavior.
- **Acceptance criteria:** JS lint and syntax checks pass locally and in CI;
  network/error and routing behavior have direct tests; checks cover all
  `app/static/*.js`.
- **Non-goals:** Introducing a frontend framework or build-time bundler.
- **Dependencies:** Q-01; independent of Python tooling.
- **Likely files:** frontend JS, Biome configuration, Docker, CI, tests.
- **Verification:** JS lint/test commands, Python unit suite, Chromium E2E.
- **Outcome:** Pinned Biome 2.6.9 runs from a Node-free Docker Compose service
  and the `Frontend JavaScript quality` CI job over every frontend module.
  Warnings fail the gate, browser ESM import discovery covers all
  `app/static/*.js`, and Python Playwright tests exercise API error
  normalization, stale-route cancellation, route parameters, and shared DOM
  rendering and pending-action behavior.

### Q-07 Separate Liveness and Database Readiness

- **Priority:** P1
- **Status:** Completed by T75
- **Why:** `/api/health` always succeeds even while the documented runtime can
  be serving without a usable database.
- **Scope:** Keep a process liveness endpoint; add a database-aware readiness
  endpoint; update Compose and documented operational checks.
- **Acceptance criteria:** Liveness proves the process responds; readiness fails
  clearly when the database is unavailable or migration state is unusable;
  Compose distinguishes startup health from database readiness.
- **Non-goals:** Distributed tracing or external uptime monitoring.
- **Dependencies:** None.
- **Likely files:** `app/main.py`, API routes, Compose, tests, docs.
- **Verification:** Unit failure-mode tests, live container checks, full suites.
- **Outcome:** `/api/health` remains a database-independent process liveness
  check. `/api/ready` returns `200` only when PostgreSQL is reachable and the
  installed Alembic revisions match configured heads, otherwise returning
  explicit `503` readiness details. Compose startup uses liveness while a
  separate readiness service and CI check verify the migrated runtime.

### Q-08 Gate Migration Drift

- **Priority:** P1
- **Status:** Completed by T76
- **Why:** E2E applies migrations, but no explicit check proves Alembic
  migrations and SQLAlchemy metadata remain synchronized.
- **Scope:** Add a clean-database migration test and Alembic drift check to CI;
  document schema verification and upgrade expectations.
- **Acceptance criteria:** A fresh database reaches `head`; model metadata has no
  unreviewed migration drift; CI fails on missing revisions.
- **Non-goals:** Destructive downgrade testing or automatic migration generation.
- **Dependencies:** Q-07 is useful but not required.
- **Likely files:** Docker/Compose, CI, migration tests, database docs.
- **Verification:** Fresh migration, drift check, full unit and E2E suites.
- **Outcome:** CI removes the E2E database volume before startup, upgrades the
  resulting clean PostgreSQL database to `head`, asserts that the installed
  revision is a configured head, and runs `alembic check` before readiness and
  browser tests. A unit contract test protects the ordered CI gates, while the
  migration guide documents upgrade, head, and drift verification without
  automatic generation or destructive downgrade behavior.

### Q-09 Replace Runtime Asserts with Domain Errors

- **Priority:** P1
- **Status:** Completed by T77
- **Why:** Pairing code uses assertions for required invariants. Python can
  remove them under optimized mode, weakening runtime protection.
- **Scope:** Replace production `assert` statements with explicit domain
  validation and stable, tested error outcomes.
- **Acceptance criteria:** No production assertions guard external or persistent
  state; every replaced branch has a test; optimized Python behaves identically.
- **Non-goals:** Rewriting pairing policy or error-response architecture.
- **Dependencies:** None.
- **Likely files:** `app/pairing/`, route tests, domain tests.
- **Verification:** Optimized-mode focused tests, full unit and E2E suites.
- **Outcome:** All five production pairing assertions now raise existing
  pairing domain errors with stable messages. Focused tests exercise every
  replaced branch, an AST boundary test prevents production assertions from
  returning, and the focused suite passes under optimized Python.

### Q-10 Add Correlated Structured Runtime Errors

- **Priority:** P2
- **Status:** Completed by T78
- **Why:** Runtime logs are sparse and do not associate requests with failures
  or unexpected exception responses.
- **Scope:** Add request IDs, structured exception logging, and sanitized error
  metadata while preserving the public API error contract.
- **Acceptance criteria:** Unexpected failures receive a response-safe request
  ID and correlated server log; expected 4xx errors remain appropriately quiet;
  tests prove secrets and stack traces are not exposed.
- **Non-goals:** A hosted observability platform or sensitive-data capture.
- **Dependencies:** Q-07; avoids overlap with health work.
- **Likely files:** application middleware, error handlers, configuration, tests.
- **Verification:** Unit error-path tests, live log check, full suites.
- **Outcome:** Every HTTP response now carries a server-generated
  `X-Request-ID`. Unexpected failures retain Starlette's generic plain-text 500
  body while producing one correlated structured server event containing only
  the request ID, method, route template, status, and exception class. FastAPI
  4xx bodies remain unchanged and quiet. Focused tests verify secret and
  traceback data never enters the response or structured log.

### Q-11 Define Backup and Recovery Operations

- **Priority:** P2
- **Status:** Completed by T79
- **Why:** PostgreSQL is persistent, but repository documentation does not
  define backup, restore, retention, or recovery verification.
- **Scope:** Document PostgreSQL dump/restore commands and provide a small
  Compose-based import/export tool.
- **Acceptance criteria:** Operators have repeatable dump/import commands and
  deployment-specific recovery suggestions without repository-defined policy.
- **Non-goals:** Managed cloud backup service or production data handling.
- **Dependencies:** Q-08.
- **Likely files:** `tools/`, Compose, `docs/GETTING_STARTED.md`, ops docs.
- **Verification:** Focused helper contract test, documentation validation,
  full suites.
- **Outcome:** `database_dump.ps1` exports plain SQL without ownership or
  privilege statements and imports a dump with `ON_ERROR_STOP=1` through the
  PostgreSQL Compose service. The getting-started guide documents equivalent
  commands and asks operators to choose storage, access, retention, and recovery
  ownership while periodically testing disposable restores. Scheduling and
  automated backup policy remain intentionally out of scope.

### Q-12 Protect Network-Exposed Administration

- **Priority:** P2, mandatory before public deployment
- **Status:** Completed by T85
- **Why:** SQLAdmin and mutation APIs were unauthenticated, so the previous
  physically protected single-operator assumption did not transfer to a shared
  or internet-facing environment.
- **Scope:** Implement the role and delivery contract in `docs/ROLES.md`;
  protect operator APIs and SQLAdmin consistently; retain public read-only
  spectator behavior and public player creation.
- **Acceptance criteria:** Unauthorized access cannot mutate data or open admin;
  approved operator roles can perform existing workflows; tests cover boundary
  cases; deployment fails closed when security configuration is absent.
- **Non-goals:** Multi-operator conflict resolution unless separately specified.
- **Dependencies:** Explicit operator decisions on identity provider, roles,
  session/token design, and exposure model.
- **Likely files:** auth modules, middleware/dependencies, frontend, docs/tests.
- **Verification:** Authorization matrix tests, unit suite, full E2E suite,
  deployment configuration test.
- **Outcome:** T81–T85 added a shared-password OPERATOR session, default-deny API
  mutation authorization, shared SQLAdmin protection, System-page operator
  access, and production configuration guidance. PUBLIC retains all reads and
  player creation only; all other API mutations and SQLAdmin require OPERATOR.
  Startup fails closed without valid security configuration, deployment wiring
  is tested, and full unit, coverage, Biome, and Chromium gates passed.

## Recommended Delivery Sequence

1. Q-01: automatic pull-request gates.
2. Q-02: Ruff.
3. Q-03: locked dependencies.
4. Q-09: explicit runtime invariants.
5. Q-07: liveness/readiness split.
6. Q-08: migration drift checks.
7. Q-04 and Q-05: typing and coverage baselines.
8. Q-06: JavaScript quality gates.
9. Q-10 and Q-11: observability and recovery.
10. Q-12 only after deployment and identity policy decisions.

## Agent Handoff Template

Copy the selected item into a normal workflow task. Use this completion prompt:

```text
Implement QUALITY.md item Q-XX only.
Read the item's evidence, scope, non-goals, dependencies, acceptance criteria,
and verification requirements. Ask before choosing any policy semantics not
already decided in the document. Follow repository-local task bookkeeping.
```

Before implementation, replace `Q-XX`, confirm all dependencies are complete,
and create the task artifact required by `docs/workflow/README.md`.

## Definition of Done for an Audit Item

- The item remains within its stated scope and non-goals.
- All acceptance criteria are demonstrably met.
- Local and CI quality commands are documented and repeatable.
- The full unit and Chromium E2E completion gates pass.
- Any shipped configuration examples match runtime behavior.
- The workflow task and changelog record actual validation and residual risk.
