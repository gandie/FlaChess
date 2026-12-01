# FastAPI CRUD and Form Helpers

## Current Selection

Fla Chess uses FastCRUD for generated entity APIs and SQLAdmin for the
operator-only database administration interface. Handwritten FastAPI routes
remain responsible for domain workflows that generic CRUD cannot represent
safely.

## FastCRUD

FastCRUD generates asynchronous CRUD routers from SQLAlchemy models and
Pydantic create/update schemas. The project registers these routes in
`app.routes.crud` through the shared `app.database.get_session` dependency.

Generated routes exist for:

- players;
- tournaments and tournament participants;
- tournament phases and sections;
- section tie-breaks and participants;
- tournament rounds and round participants;
- games.

Use a generated router when an entity can be read or changed independently
without composing multiple records or invoking lifecycle policy. The schema
still defines the public validation contract; generated routing is not a
substitute for Pydantic validation.

Some generated methods are deliberately omitted:

- section tie-break mutations use dedicated lock-aware routes;
- section membership mutations, round participation writes, and game writes
  use dedicated validation routes;
- lifecycle changes use explicit transition commands.

All generated and handwritten mutation routes pass through the same default-deny
operator middleware. Player creation and operator login are the only public
mutations.

## SQLAdmin

SQLAdmin is mounted at `/admin` after database-backed startup and registers all
12 persisted domain models. Its model views provide list, detail, search, and
supported form operations.

The SQLAdmin authentication backend uses the same signed operator session as
the API. It does not maintain a second password, cookie, or role system:

- anonymous browser access redirects to SQLAdmin sign-in;
- direct anonymous administration mutations do not reach model operations;
- a successful API login authorizes both surfaces;
- API and SQLAdmin logout clear the same cookie.

SQLAdmin is an internal operator tool, not the public tournament interface.
Lifecycle or workflow constraints that cannot be expressed safely by a form are
kept in application routes rather than delegated to editable administration
fields.

## When to Add a Route

Prefer generic FastCRUD only for stable record-level operations. Add an
explicit route or service when a change must:

- span several records in one transaction;
- check tournament or section lifecycle;
- lock and revalidate mutable state;
- combine cross-entity validation;
- return a screen-oriented aggregate;
- encode operator-facing recovery behavior;
- preserve an approval-sensitive policy boundary.

Examples include pairing preview/confirmation, section activation, standing
recomputation, registration, withdrawal/re-entry, and tournament closeout.

## Adding an Entity

1. Define the SQLAlchemy model with a generated `BIGINT` `id`.
2. Add a reviewed Alembic migration.
3. Add focused create, update, and read schemas.
4. Decide whether generic CRUD is sufficient or a domain route is required.
5. If using FastCRUD, register it through the existing helper and session
   dependency.
6. If exposing SQLAdmin, add a model view and preserve the shared operator
   authentication boundary.
7. Add route, authorization, migration, and workflow tests.

This keeps the generated surface small while preserving explicit ownership of
tournament rules in domain services.

## Alternatives Not Adopted

The project does not currently use FastAPI SQLAlchemy Toolkit, CRUDAdmin,
fastapi-crudrouter, Fastisan, fsgenerator, or FastAPI-Forge. They are not
additional supported integration paths. Reconsidering one of them requires a
new task with a concrete repository problem to solve, not an assumption that a
code generator is preferable.
