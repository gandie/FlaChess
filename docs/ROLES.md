# Fla Chess Roles and Authorization Plan

## Purpose

This document defines the authorization contract for Q-12 and the delivery
plan that implements it. Runtime code, deployment examples, and user interfaces
must follow this contract once the implementation tasks begin.

The selected identity model is one shared operator credential. There are no
accounts, passwords, or role records for individual players or spectators.

## Role Concept

Fla Chess has exactly two roles:

| Role | How it is acquired | Intended use |
| --- | --- | --- |
| `PUBLIC` | Default for every request without a valid operator session | Spectators, player-directory readers, and players creating reusable player records |
| `OPERATOR` | Sign in with the configured shared operator password | Tournament setup, operation, recovery controls, and SQLAdmin |

Roles describe server-enforced authority. A control hidden in the frontend is
not an authorization boundary.

## Authorization Matrix

| Capability | PUBLIC | OPERATOR |
| --- | ---: | ---: |
| Open the SPA, static assets, API documentation, health, and readiness | Yes | Yes |
| Read tournaments, players, registrations, pairings, results, standings, and workspace data | Yes | Yes |
| Create a reusable player record through the player API | Yes | Yes |
| Update or delete a player record | No | Yes |
| Create, update, or delete any other domain record | No | Yes |
| Run lifecycle, pairing, result, standing-recompute, or recovery mutations | No | Yes |
| Open or mutate through SQLAdmin | No | Yes |

HTTP method is not a substitute for policy: the only public mutations are the
operator sign-in request and player creation. A new API mutation must be
operator-only unless this document is deliberately changed.

## Operator Authentication Mechanics

The approved mechanism is a shared password with a signed, HTTP-only session
cookie:

1. Deployment supplies an operator password and a high-entropy session signing
   secret through environment configuration.
2. A public sign-in endpoint accepts the shared password and compares it with a
   constant-time comparison. Failed sign-in never reveals whether any operator
   account exists.
3. Successful sign-in writes only an operator-role marker to the signed server
   session. The password and password-derived value are not stored in cookies.
4. The cookie is HTTP-only and SameSite Lax. Public HTTPS deployment sets its
   Secure flag; local HTTP development may explicitly disable that flag. The
   cookie and signed timestamp expire after 14 days.
5. A public session-status endpoint reports whether the current browser is
   `PUBLIC` or `OPERATOR`; it exposes no credential or secret.
6. An operator-only sign-out endpoint clears the session. Signing-secret
   rotation also invalidates all existing operator sessions.
7. API requests for protected mutations return `401` JSON before the handler or
   database session performs work.
8. SQLAdmin uses the same session and redirects unauthenticated browser requests
   to its sign-in page.

The session cookie is signed, not encrypted. It therefore contains no player,
credential, or private business data. The signing secret is not an operator
password and must be generated independently.

## Required Configuration

The implementation must add explicit operator configuration:

| Setting | Meaning |
| --- | --- |
| `OPERATOR_PASSWORD` | Shared credential accepted at operator sign-in |
| `OPERATOR_SESSION_SECRET` | High-entropy key used to sign the session cookie |
| `OPERATOR_SESSION_SECURE_COOKIE` | Explicit `true` for HTTPS or `false` for local HTTP |

When `DATABASE_URL` enables the stateful application, startup must fail if any
operator setting is absent, malformed, or insecurely empty. A database-free
process may still serve the public frontend and independent health check for
development and unit tests, but no protected operation is usable without the
database. Missing security configuration must never disable authentication
while preserving mutations.

Local example values must be clearly marked as development-only. Public
deployment must replace all example secrets and terminate HTTPS before enabling
operator sign-in. Secret rotation invalidates sessions and requires no database
migration.

## API Boundary

The implementation should enforce mutation policy at one central API boundary
with a small explicit public-mutation allowlist:

```text
PUBLIC mutating exceptions:
- POST /api/auth/login
- POST /api/players

Every other POST, PUT, PATCH, or DELETE under /api:
- require OPERATOR
```

`GET` and `HEAD` under `/api` remain public. This default-deny shape protects
future mutation routes as they are added. Tests must enumerate the registered
routes and prove that the allowlist contains the only public mutations.

The login endpoint is intentionally not an identity registry. It does not
create player-user associations, support password reset, distinguish multiple
operators, or expose recovery questions.

## SQLAdmin Boundary

SQLAdmin must receive an authentication backend that reads the same main-app
session as the API. It must not maintain a second password, cookie format, or
role model.

The backend must gate its list, detail, form, create, edit, delete, login, and
logout paths consistently. Direct access to `/admin` without an operator
session redirects to SQLAdmin sign-in; unauthenticated direct mutation requests
must not reach model operations.

## Frontend Behavior

The current System page is the operator entry point:

- It shows the current role from the session-status endpoint.
- PUBLIC sees a password form with clear failure feedback and no remembered
  password.
- A successful login refreshes role state without requiring a page reload.
- OPERATOR sees sign-out and an explicit link to `/admin`.
- Operator-only controls remain hidden or disabled when PUBLIC, but the server
  remains the authoritative boundary.

Read-only navigation, tournament displays, standings, player lists, and public
player creation remain available without sign-in. Existing operator workflows
continue unchanged after sign-in. A `401` from a stale session must be shown as
an authentication-required state rather than a generic server error.

## Delivery Plan

Each step below is sized to become one normal workflow task. A later step may
depend on an earlier step but must not bundle unrelated behavior.

### 1. Establish authentication configuration and session endpoints

Add operator configuration validation, the shared session service, login,
session-status, logout, and secure cookie middleware. Start fail-closed when
the database-backed app lacks valid security configuration. Test valid and
invalid configuration, wrong passwords, session creation, and logout.

**Completed by T81.**

### 2. Enforce the default-deny API mutation boundary

Protect all mutation methods under `/api`, retain only login and player creation
as public exceptions, and normalize protected failures to JSON `401`. Add a route
matrix test so new mutation routes cannot silently become public.

**Completed by T82.**

### 3. Protect SQLAdmin with the shared operator session

Connect SQLAdmin to the shared authentication backend. Verify anonymous access
and anonymous direct form submissions cannot open, create, edit, or delete;
verify an API-authenticated operator can use existing admin workflows.

**Completed by T83.**

### 4. Add operator access and state to the current frontend

Add System-page sign-in, role display, sign-out, and the operator-only SQLAdmin
link. Load session state centrally and present `401` responses consistently.
Keep player creation and all read-only screens public.

**Completed by T84.**

### 5. Complete deployment hardening and Q-12 acceptance proof

Wire required values through local and container examples, document production
secret, TLS, and rotation requirements, and add unit plus Chromium coverage for
public reads, allowed player creation, blocked PUBLIC mutations, operator
mutations, SQLAdmin access, and missing-configuration startup failure. This
task closes Q-12 only after the full unit, coverage, and E2E gates pass.

**Completed by T85.**

## Acceptance Proof

Q-12 is complete only when tests demonstrate:

- PUBLIC can open the SPA and read every existing public data projection.
- PUBLIC can create a player but cannot update or delete that player.
- PUBLIC cannot perform any other API mutation, including direct requests that
  bypass the frontend.
- PUBLIC cannot open SQLAdmin or submit SQLAdmin mutations.
- OPERATOR sign-in preserves all existing setup and operation workflows.
- The same OPERATOR session authorizes API and SQLAdmin access.
- Wrong or stale sessions receive explicit authentication failures.
- A stateful deployment without required security configuration does not start.
- The full coverage-enabled unit gate and Chromium E2E suite pass.

All acceptance items above are proven by the T81–T85 test and workflow evidence.
Q-12 is complete as of T85.

## Explicit Non-Goals

This plan does not add accounts per player, invitations, password recovery,
role assignment tables, multi-operator audit identity, OAuth, SSO, an identity
provider, password history, or conflict-resolution policy. Deployment-level TLS
termination and edge rate limiting remain infrastructure concerns; the
application still uses secure cookie and fail-closed configuration mechanics.
